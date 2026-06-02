"""本地数据缓存"""

import pandas as pd
from pathlib import Path
from ..config import DATA_DIR


class DataCache:
    def __init__(self, cache_dir: Path = DATA_DIR):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, code: str, start: str, end: str) -> Path:
        return self.cache_dir / f"{code}_{start}_{end}.parquet"

    def load(self, code: str, start: str, end: str) -> pd.DataFrame | None:
        path = self._path(code, start, end)
        if path.exists():
            return pd.read_parquet(path)
        return None

    def save(self, df: pd.DataFrame, code: str, start: str, end: str):
        df.to_parquet(self._path(code, start, end), index=False)

    def clear(self):
        for f in self.cache_dir.glob("*.parquet"):
            f.unlink()
