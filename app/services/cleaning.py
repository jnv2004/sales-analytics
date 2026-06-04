import pandas as pd
import numpy as np
from datetime import datetime
import re


class DataCleaningPipeline:
    """
    Automated data cleaning pipeline for sales datasets.
    Handles missing values, duplicates, type conversions, and normalization.
    """

    def __init__(self):
        self.report = {
            'original_rows': 0,
            'final_rows': 0,
            'duplicates_removed': 0,
            'missing_values_handled': 0,
            'invalid_records_removed': 0,
            'columns_standardized': [],
            'date_columns_converted': [],
            'warnings': [],
            'errors': []
        }

        # Column name mappings for auto-detection
        self.column_aliases = {
            'order_date': ['date', 'order_date', 'sale_date', 'transaction_date', 'purchase_date', 'orderdate'],
            'product_name': ['product', 'product_name', 'item', 'item_name', 'product_description', 'productname'],
            'customer_name': ['customer', 'customer_name', 'client', 'client_name', 'buyer', 'customername'],
            'quantity': ['qty', 'quantity', 'units', 'amount_sold', 'count', 'units_sold'],
            'unit_price': ['price', 'unit_price', 'selling_price', 'sale_price', 'unitprice', 'cost'],
            'total_amount': ['total', 'total_amount', 'revenue', 'total_sales', 'total_price', 'totalamount', 'sales'],
            'category': ['category', 'product_category', 'type', 'product_type', 'department'],
            'region': ['region', 'area', 'territory', 'location', 'zone', 'geography'],
            'discount': ['discount', 'discount_percent', 'discount_rate', 'promo'],
            'profit': ['profit', 'net_profit', 'margin', 'gross_profit'],
            'customer_email': ['email', 'customer_email', 'contact_email'],
            'sales_channel': ['channel', 'sales_channel', 'source', 'platform'],
        }

    def clean(self, df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
        """
        Run the full cleaning pipeline on a DataFrame.
        Returns (cleaned_df, report_dict).
        """
        self.report['original_rows'] = len(df)

        # Step 1: Standardize column names
        df = self._standardize_columns(df)

        # Step 2: Remove exact duplicates
        df = self._remove_duplicates(df)

        # Step 3: Handle missing values
        df = self._handle_missing_values(df)

        # Step 4: Convert date columns
        df = self._convert_dates(df)

        # Step 5: Clean numeric columns
        df = self._clean_numerics(df)

        # Step 6: Normalize categorical columns
        df = self._normalize_categoricals(df)

        # Step 7: Detect and remove invalid records
        df = self._remove_invalid_records(df)

        # Step 8: Derive computed columns if missing
        df = self._derive_computed_columns(df)

        self.report['final_rows'] = len(df)
        return df, self.report

    def _standardize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lowercase, strip, replace spaces/special chars in column names."""
        original_cols = df.columns.tolist()
        df.columns = [
            re.sub(r'[^a-z0-9_]', '_', col.lower().strip().replace(' ', '_'))
            for col in df.columns
        ]
        # Map aliases to standard names
        rename_map = {}
        for std_name, aliases in self.column_aliases.items():
            for col in df.columns:
                if col in aliases and col != std_name:
                    rename_map[col] = std_name
                    break
        if rename_map:
            df = df.rename(columns=rename_map)

        self.report['columns_standardized'] = df.columns.tolist()
        return df

    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove exact duplicate rows."""
        before = len(df)
        df = df.drop_duplicates()
        removed = before - len(df)
        self.report['duplicates_removed'] = removed
        if removed > 0:
            self.report['warnings'].append(f'Removed {removed} duplicate rows')
        return df

    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fill or drop missing values based on column type."""
        missing_before = df.isnull().sum().sum()
        for col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].fillna('Unknown')
            elif col in ['quantity', 'total_amount', 'unit_price']:
                df[col] = df[col].fillna(0)
            else:
                df[col] = df[col].fillna(df[col].median() if df[col].notna().any() else 0)

        missing_after = df.isnull().sum().sum()
        self.report['missing_values_handled'] = int(missing_before - missing_after)
        return df

    def _convert_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Detect and convert date columns to datetime."""
        date_cols = []
        for col in df.columns:
            if 'date' in col or 'time' in col:
                try:
                    df[col] = pd.to_datetime(df[col], infer_datetime_format=True, errors='coerce')
                    date_cols.append(col)
                except Exception:
                    pass
        self.report['date_columns_converted'] = date_cols
        return df

    def _clean_numerics(self, df: pd.DataFrame) -> pd.DataFrame:
        """Convert numeric columns, strip currency symbols."""
        numeric_cols = ['unit_price', 'total_amount', 'quantity', 'discount', 'profit', 'cost_price']
        for col in numeric_cols:
            if col in df.columns:
                if df[col].dtype == 'object':
                    df[col] = df[col].astype(str).str.replace(r'[$,€£¥%]', '', regex=True).str.strip()
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
                else:
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        return df

    def _normalize_categoricals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Title-case and strip categorical string columns."""
        cat_cols = ['category', 'region', 'sales_channel', 'customer_name', 'product_name']
        for col in cat_cols:
            if col in df.columns and df[col].dtype == 'object':
                df[col] = df[col].astype(str).str.strip().str.title()
        return df

    def _remove_invalid_records(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove rows with negative prices, zero quantities, or future dates."""
        before = len(df)
        if 'unit_price' in df.columns:
            df = df[df['unit_price'] >= 0]
        if 'quantity' in df.columns:
            df = df[df['quantity'] > 0]
        if 'total_amount' in df.columns:
            df = df[df['total_amount'] >= 0]
        if 'order_date' in df.columns:
            df = df[df['order_date'] <= pd.Timestamp.now()]

        removed = before - len(df)
        self.report['invalid_records_removed'] = removed
        if removed > 0:
            self.report['warnings'].append(f'Removed {removed} invalid records')
        return df

    def _derive_computed_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Derive total_amount or profit if they can be calculated."""
        if 'total_amount' not in df.columns:
            if 'unit_price' in df.columns and 'quantity' in df.columns:
                df['total_amount'] = df['unit_price'] * df['quantity']
                self.report['warnings'].append('Derived total_amount from unit_price × quantity')

        if 'profit' not in df.columns:
            if 'total_amount' in df.columns and 'cost_price' in df.columns and 'quantity' in df.columns:
                df['profit'] = df['total_amount'] - (df['cost_price'] * df['quantity'])

        return df
