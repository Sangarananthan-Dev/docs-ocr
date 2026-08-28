import os
import json
# Disable Hugging Face symlinks on Windows to avoid privilege issues
os.environ["HF_HUB_DISABLE_SYMLINKS"] = "1"

import re
from pathlib import Path
from docling.document_converter import DocumentConverter
import pandas as pd

class TrustDocumentExtractor:
    def __init__(self):
        # Initialize the Docling document converter
        self.converter = DocumentConverter()

    def extract(self, pdf_path: str | Path) -> dict:
        """
        Extracts structural text and tables from a PDF using Docling,
        then normalizes it into a structured dictionary.
        """
        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found at {pdf_path}")

        # Run Docling conversion
        result = self.converter.convert(pdf_path)
        doc = result.document

        # 1. Export document to Markdown for metadata extraction
        markdown_text = doc.export_to_markdown()

        # 2. Extract Metadata using Regex heuristics
        metadata = self._extract_metadata(markdown_text)

        # 3. Extract Tables
        transactions = []
        raw_tables = []
        
        for table_ix, table in enumerate(doc.tables):
            # Export each table to a Pandas DataFrame
            df = table.export_to_dataframe(doc=doc)
            raw_tables.append(df)
            
            # Check if this table represents the transaction log
            if self._is_transaction_table(df):
                transactions.extend(self._parse_transactions(df))

        # If no tables were identified as transactions, let's fallback to combining all tables
        # or logging that none were found.
        return {
            "metadata": metadata,
            "transactions": transactions,
            "raw_markdown": markdown_text[:2000]  # Return preview of raw text
        }

    def _extract_metadata(self, text: str) -> dict:
        """
        Runs heuristics to find common trust statement metadata fields in parsed text.
        """
        metadata = {
            "trust_name": None,
            "account_number": None,
            "statement_date": None,
            "opening_balance": None,
            "closing_balance": None
        }

        # Normalize markdown tables and spacing for easier regex matching
        clean_text = text.replace("|", " ")
        clean_text = re.sub(r" {2,}", " ", clean_text)
        
        # Split text into lines for line-based matching
        lines = [line.strip() for line in clean_text.split("\n") if line.strip()]

        # 1. Trust Name Heuristics
        trust_patterns = [
            r"(?:Trust Account Name|Trust Name|Trust|Account Name)\s*:\s*(.*?)\s*(?:Statement Date|Account Number|Opening Balance|$)",
            r"([A-Za-z0-9\s&]+Trust[A-Za-z0-9\s&]*)"
        ]
        for pattern in trust_patterns:
            for line in lines:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    name = match.group(1).strip()
                    # Skip noise matches
                    if name.lower() in ["account name", "trust name", "trust", "name"]:
                        continue
                    name = name.strip(",.- ")
                    metadata["trust_name"] = name
                    break
            if metadata["trust_name"]:
                break

        # 2. Account Number Heuristics
        acct_patterns = [
            r"(?:Account Number|Account No|Account|Acc|A/c|Portfolio)\s*:\s*([A-Za-z0-9\-]+)",
            r"(?:Account Number|Account No|Account|Acc|A/c|Portfolio)\s+([A-Za-z0-9\-]+)"
        ]
        for pattern in acct_patterns:
            for line in lines:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    val = match.group(1).strip()
                    if val.lower() not in ["number", "no", "value"]:
                        metadata["account_number"] = val
                        break
            if metadata["account_number"]:
                break

        # 3. Date / Period Heuristics
        date_patterns = [
            r"(?:Statement Date|Date of Statement)\s*:\s*([A-Za-z0-9\s,\/\-]+)",
            r"(?:Period|Statement Period|For the period)\s*:\s*([A-Za-z0-9\s,\/\-\(\)]+)"
        ]
        for pattern in date_patterns:
            for line in lines:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    metadata["statement_date"] = match.group(1).strip()
                    break
            if metadata["statement_date"]:
                break

        # 4. Balance Heuristics
        opening_patterns = [
            r"(?:Opening Balance|Beginning Balance|Beginning Val|Start Balance)\s*:\s*\$?([0-9,]+\.[0-9]{2})",
            r"(?:Opening Balance|Beginning Balance|Beginning Val|Start Balance)\s+\$?([0-9,]+\.[0-9]{2})"
        ]
        for pattern in opening_patterns:
            for line in lines:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    metadata["opening_balance"] = self._parse_amount(match.group(1))
                    break
            if metadata["opening_balance"] is not None:
                break

        closing_patterns = [
            r"(?:Closing Balance|Ending Balance|Ending Val|Ending Asset Value|End Balance)\s*:\s*\$?([0-9,]+\.[0-9]{2})",
            r"(?:Closing Balance|Ending Balance|Ending Val|Ending Asset Value|End Balance)\s+\$?([0-9,]+\.[0-9]{2})"
        ]
        for pattern in closing_patterns:
            for line in lines:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    metadata["closing_balance"] = self._parse_amount(match.group(1))
                    break
            if metadata["closing_balance"] is not None:
                break

        return metadata

    def _is_transaction_table(self, df: pd.DataFrame) -> bool:
        """
        Determines if a DataFrame is a transaction table by checking for common column headers.
        """
        # Convert columns to string and lowercase
        cols = [str(c).lower() for c in df.columns]
        
        # Check if column names or first row contain transaction keywords
        keywords = {"date", "transaction", "description", "details", "amount", "balance", "deposit", "withdrawal", "debit", "credit"}
        
        # Count column matches
        matched_cols = sum(1 for col in cols if any(kw in col for kw in keywords))
        
        # Also check first row content as headers sometimes get parsed as row 0
        matched_row0 = 0
        if not df.empty:
            row0_values = [str(val).lower() for val in df.iloc[0].values]
            matched_row0 = sum(1 for val in row0_values if any(kw in val for kw in keywords))

        # If at least 2 headers match keywords, it's likely a transaction table
        return matched_cols >= 2 or matched_row0 >= 2

    def _parse_transactions(self, df: pd.DataFrame) -> list[dict]:
        """
        Parses a pandas DataFrame of transactions into a list of normalized transaction dictionaries.
        """
        transactions = []
        
        if df.empty:
            return transactions

        # Copy and clean headers
        df_clean = df.copy()
        
        # If the first row contains header keywords, make it the header
        cols = [str(c).lower() for c in df_clean.columns]
        row0 = [str(val).lower() for val in df_clean.iloc[0].values]
        keywords = {"date", "desc", "amount", "balance", "debit", "credit"}
        
        if sum(1 for val in row0 if any(kw in val for kw in keywords)) > sum(1 for col in cols if any(kw in col for kw in keywords)):
            df_clean.columns = df_clean.iloc[0]
            df_clean = df_clean.iloc[1:].reset_index(drop=True)

        # Standardize column mapping
        col_mapping = {}
        for original_col in df_clean.columns:
            col_lower = str(original_col).lower().strip()
            if "date" in col_lower:
                col_mapping["date"] = original_col
            elif any(kw in col_lower for kw in ["desc", "detail", "particular"]):
                col_mapping["description"] = original_col
            elif any(kw in col_lower for kw in ["amount", "value", "amt"]):
                col_mapping["amount"] = original_col
            elif "debit" in col_lower or "withdrawal" in col_lower:
                col_mapping["debit"] = original_col
            elif "credit" in col_lower or "deposit" in col_lower:
                col_mapping["credit"] = original_col
            elif "balance" in col_lower or "bal" in col_lower:
                col_mapping["balance"] = original_col

        # Iterate rows and extract data
        for _, row in df_clean.iterrows():
            # Get values safely
            raw_date = row.get(col_mapping.get("date")) if "date" in col_mapping else None
            raw_desc = row.get(col_mapping.get("description")) if "description" in col_mapping else None
            raw_bal = row.get(col_mapping.get("balance")) if "balance" in col_mapping else None
            
            # Handle amount / debit / credit logic
            raw_amt = None
            if "amount" in col_mapping:
                raw_amt = row.get(col_mapping["amount"])
            elif "debit" in col_mapping or "credit" in col_mapping:
                debit_val = row.get(col_mapping.get("debit")) if "debit" in col_mapping else None
                credit_val = row.get(col_mapping.get("credit")) if "credit" in col_mapping else None
                
                parsed_debit = self._parse_amount(debit_val) if debit_val else 0.0
                parsed_credit = self._parse_amount(credit_val) if credit_val else 0.0
                
                # Check for empty cells parsed as NaN or empty string
                if parsed_debit != 0.0:
                    raw_amt = -parsed_debit
                elif parsed_credit != 0.0:
                    raw_amt = parsed_credit

            # Skip empty rows (must have at least date or amount/description)
            if pd.isna(raw_date) and pd.isna(raw_desc) and pd.isna(raw_amt):
                continue
                
            # If the header row was duplicated or contains column names, skip it
            if str(raw_date).lower() == "date" or str(raw_desc).lower() == "description":
                continue

            # Standardize transaction object
            tx = {
                "date": str(raw_date).strip() if not pd.isna(raw_date) else "",
                "description": str(raw_desc).strip() if not pd.isna(raw_desc) else "",
                "amount": self._parse_amount(raw_amt) if raw_amt is not None else 0.0,
                "balance": self._parse_amount(raw_bal) if raw_bal is not None else 0.0
            }
            transactions.append(tx)

        return transactions

    def _parse_amount(self, value) -> float:
        """
        Parses numerical currency string (e.g. "$1,234.56" or "(123.45)" or "-100") into float.
        """
        if value is None or pd.isna(value):
            return 0.0
        
        # If already a number
        if isinstance(value, (int, float)):
            return float(value)

        val_str = str(value).strip()
        if not val_str:
            return 0.0

        # Handle parentheses representing negative values e.g. (100.00)
        is_negative = False
        if val_str.startswith("(") and val_str.endswith(")"):
            is_negative = True
            val_str = val_str[1:-1]

        # Remove currency symbols and commas
        val_str = re.sub(r"[^\d\.\-]", "", val_str)

        try:
            parsed = float(val_str)
            return -parsed if is_negative else parsed
        except ValueError:
            return 0.0

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python extractor.py <pdf_path>")
        sys.exit(1)
        
    extractor = TrustDocumentExtractor()
    results = extractor.extract(sys.argv[1])
    print(json.dumps(results, indent=2))
