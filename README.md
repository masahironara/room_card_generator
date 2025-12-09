# 部屋割りカード生成ツール

CSVファイルから参加者の情報を読み込み、部屋割りカードをPDF形式で生成するPythonツールです。

## インストール

必要なパッケージをインストールします：

```bash
# macOS
pip install pandas reportlab

# Windows
pip install pandas reportlab
```

## 使用方法

1. `code.py` の設定を変更（CSVファイルのパス、出力PDF名、モードなど）
2. CSVファイルを準備（`example.csv` を参考）
   - 必須カラム: `名前`, `頭文字`, `部屋`
   - 任意カラム: `所属`, `前泊部屋`
3. 実行

```bash
# macOS
python3 code.py

# Windows
python code.py
```

## モード設定

`code.py` の `MODE` 変数で出力を制御：
- `0`: 全ての行を出力
- `1`: 前泊者を除いた一般参加者のみ
- `2`: 前泊者のみ
