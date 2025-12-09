import pandas as pd
import sys
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

# ===== 設定 =====
CSV_PATH = "example.csv" # 読み込むCSVファイルパス
OUTPUT_PDF = "room_cards.pdf" # 出力するPDFファイルパス

# カードサイズ設定
# A4を9分割
CARD_WIDTH = 99 * mm
CARD_HEIGHT = 70 * mm

# フォント設定
FONT = "HeiseiKakuGo-W5"

# フォントサイズ設定
NAME_FONT_SIZE = 24
AFFILIATION_FONT_SIZE = 10
ROOM_FONT_SIZE = 14
SMALL_FONT_SIZE = 8
INITIAL_FONT_SIZE = 16
NOTE_FONT_SIZE = 7

# モード設定
# 0 = 全ての行を出力
# 1 = 前泊部屋がnullの行を出力(前泊者を除いた一般参加者)
# 2 = 前泊部屋がnullでない行を出力(前泊者のみ)
MODE = 0
# ======================================


def draw_card(c, name, room, room_pre=None, initials=None, affiliation=None):
    """
    1枚のカードに、名前と部屋番号などを書き込む。
    c: reportlab の canvas オブジェクト
    name: 名前
    room: 部屋番号（文字列）
    room_pre: 前泊部屋番号（文字列、任意）
    initials: 頭文字（任意）
    affiliation: 所属（任意）
    """

    # 背景を白で塗る
    c.setFillGray(1.0)
    c.rect(0, 0, CARD_WIDTH, CARD_HEIGHT, stroke=0, fill=1)

    # 余白
    margin_x = 5 * mm
    margin_y = 5 * mm

    # 名前（中央寄せ）
    c.setFillGray(0.0)
    c.setFont(FONT, NAME_FONT_SIZE)
    name_text = str(name)
    name_width = c.stringWidth(name_text, FONT, NAME_FONT_SIZE)
    name_x = (CARD_WIDTH - name_width) / 2
    name_y = CARD_HEIGHT / 2 + 10 * mm
    c.drawString(name_x, name_y, name_text)

    # 所属（名前の下、中央寄せ）
    if affiliation and str(affiliation).strip():
        c.setFont(FONT, AFFILIATION_FONT_SIZE)
        affiliation_text = str(affiliation)
        affiliation_width = c.stringWidth(affiliation_text, FONT, AFFILIATION_FONT_SIZE)
        affiliation_x = (CARD_WIDTH - affiliation_width) / 2
        affiliation_y = CARD_HEIGHT / 2 + 4 * mm
        c.drawString(affiliation_x, affiliation_y, affiliation_text)

    # 部屋（中央寄せ）
    c.setFont(FONT, ROOM_FONT_SIZE)
    
    # 前泊部屋がある場合は両方表示
    if room_pre:
        # 数値の場合は整数に変換（小数点を除去）
        try:
            room_pre_display = str(int(float(room_pre)))
        except (ValueError, TypeError):
            room_pre_display = room_pre
        room_text = f"前泊: {room_pre_display}  部屋: {room}"
        room_y = CARD_HEIGHT / 2 - 14 * mm
    else:
        room_text = f"部屋番号: {room}"
        room_y = CARD_HEIGHT / 2 - 14 * mm
    
    room_width = c.stringWidth(room_text, FONT, ROOM_FONT_SIZE)
    room_x = (CARD_WIDTH - room_width) / 2
    c.drawString(room_x, room_y, room_text)

    # 説明欄（下部）
    c.setFont(FONT, NOTE_FONT_SIZE)
    note_y = margin_y + 0 * mm
    note_line_height = 3.5 * mm
    
    # 箇条書きの項目
    note_items = [
        "部屋は15時から利用可能です",
        "カードキーは部屋の中にあります",
        "最終日10時までにフロントでチェックアウトしてください"
    ]
    
    for i, note_item in enumerate(note_items):
        bullet = "・"
        note_text = f"{bullet} {note_item}"
        c.drawString(margin_x, note_y + (len(note_items) - 1 - i) * note_line_height, note_text)

    # 右上に頭文字（イニシャル）
    if initials and str(initials).strip():
        c.setFont(FONT, INITIAL_FONT_SIZE)
        initial_y = CARD_HEIGHT - margin_y - 3 * mm
        c.drawRightString(CARD_WIDTH - margin_x, initial_y, str(initials))


def main():
    # フォントを登録
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))
    
    # CSV読み込み
    df = pd.read_csv(CSV_PATH)
    
    # df["部屋"]とdf["前泊部屋"]を文字列として読み込む
    df["部屋"] = df["部屋"].astype(str)
    # 前泊部屋: NaNなら空文字列、NaNでなければ文字列として読み込む
    df["前泊部屋"] = df["前泊部屋"].apply(lambda x: "" if pd.isna(x) else str(x))

    # モードに応じてフィルター
    if MODE == 2:
        # "前泊部屋"が空でない行だけ残す
        print("MODE: 2(前泊者のみ)")
        df = df[df["前泊部屋"].notnull() & (df["前泊部屋"].str.strip() != "")]
    elif MODE == 1:
        # "前泊部屋"が空の行だけ残す
        print("MODE: 1(前泊者を除外)")
        df = df[df["前泊部屋"].isnull() | (df["前泊部屋"].str.strip() == "")]
    elif MODE ==0:
        print("MODE: 0(全ての行を出力)")
    else:
        sys.exit("Invalid mode selector")
        
    print(f"参加者数: {len(df)}人")

    # キャンバスを生成
    c = canvas.Canvas(OUTPUT_PDF, pagesize=(CARD_WIDTH, CARD_HEIGHT))

    for _, row in df.iterrows():
        name = row.get("名前", "")
        initials = row.get("頭文字", "")
        affiliation = row.get("所属", "")
        room_main = row.get("部屋", "")
        room_pre = row.get("前泊部屋", "")

        # 部屋番号がある場合のみカードを作成
        if room_main:
            draw_card(
                c,
                name=name,
                room=room_main,
                room_pre=room_pre,
                initials=initials,
                affiliation=affiliation,
            )
            c.showPage()

    # PDF保存
    c.save()
    print(f"出力しました: {OUTPUT_PDF}")


if __name__ == "__main__":
    main()