import time

import numpy as np
import pandas as pd


class DataAgent:
    name = "Data Intelligence Agent"

    def inspect(self, df: pd.DataFrame) -> dict:
        numeric = df.select_dtypes(include=np.number)
        return {
            "shape": {"rows": len(df), "columns": len(df.columns)},
            "columns": [
                {"name": str(c), "type": str(df[c].dtype), "missing": int(df[c].isna().sum())}
                for c in df.columns
            ],
            "duplicates": int(df.duplicated().sum()),
            "missing": int(df.isna().sum().sum()),
            "statistics": numeric.describe().to_dict() if not numeric.empty else {},
        }

    def answer(self, df: pd.DataFrame, question: str) -> dict:
        start = time.time()
        lower = question.lower()
        try:
            numeric = df.select_dtypes(include=np.number)
            text = df.select_dtypes(include=["object", "string"])
            result = None
            chart = None
            chart_alt = None

            if "top" in lower and numeric.shape[1] >= 1:
                words = lower.split()
                count = next((int(w) for w in words if w.isdigit()), 5)
                if text.shape[1] and numeric.shape[1]:
                    label_col = text.columns[0]
                    value_col = numeric.columns[0]
                    for column in numeric.columns:
                        if any(
                            term in column.lower()
                            for term in ("revenue", "sales", "amount", "profit")
                        ):
                            value_col = column
                            break
                    grouped = df.groupby(label_col, dropna=False)[value_col].sum().nlargest(count)
                    result = grouped.reset_index().to_dict("records")
                    chart = {"data": grouped.reset_index(), "x": label_col, "y": value_col}
                    chart_alt = f"Top {count} values grouped by {label_col}"
            elif "missing" in lower:
                result = df.isna().sum().to_dict()
            elif "duplicate" in lower:
                result = {"duplicate_rows": int(df.duplicated().sum())}
            elif "trend" in lower:
                date_cols = [c for c in df.columns if "date" in c.lower() or "month" in c.lower()]
                if date_cols and numeric.shape[1]:
                    date_col, value_col = date_cols[0], numeric.columns[0]
                    result = df.groupby(date_col)[value_col].sum().reset_index().to_dict("records")
                    chart = {"data": pd.DataFrame(result), "x": date_col, "y": value_col}
                    chart_alt = f"{value_col} trend by {date_col}"
                else:
                    result = numeric.mean().to_dict() if not numeric.empty else {}
            elif "average" in lower or "mean" in lower:
                result = numeric.mean().to_dict() if not numeric.empty else {}
            elif "sum" in lower or "total" in lower:
                result = numeric.sum().to_dict() if not numeric.empty else {}
            elif "describe" in lower or "summary" in lower or "stat" in lower:
                result = numeric.describe().to_dict() if not numeric.empty else {}
            else:
                result = {
                    "preview": df.head(10).to_dict("records"),
                    "numeric_summary": numeric.describe().to_dict() if not numeric.empty else {},
                }
            return {
                "success": True,
                "message": "Validated dataset operation completed.",
                "result": result,
                "chart": chart,
                "chart_alt": chart_alt,
                "duration_ms": int((time.time() - start) * 1000),
            }
        except Exception as exc:
            return {
                "success": False,
                "message": f"Data analysis failed: {exc}",
                "duration_ms": int((time.time() - start) * 1000),
            }
