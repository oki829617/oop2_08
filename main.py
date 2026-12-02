from flask import Flask, request, render_template
from datetime import datetime
import random # ランダムデータ作成のためのライブラリ

app = Flask(__name__)

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    # じゃんけんの入力画面のテンプレートを呼び出し
    return render_template('janken_form.html')


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():
    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"
    
    # <input type="radio" id="hand_rock" value="rock" name="hand">
    # <input type="radio" id="hand_scissor" value="scissor" name="hand">
    # <input type="radio" id="hand_paper" value="paper" name="hand">
    hand = request.form.get("hand", None)

    # 接待モードのチェック状態を取得（チェックあり: "on", チェックなし: None）
    is_settai = request.form.get("is_settai")

    if is_settai:
        # 未選択（後出し）の場合はグーを出したことにする
        if hand is None:
            hand = "rock"
        
        # プレイヤーの手に対して必ず負ける手をCPUに設定
        if hand == "rock":
            cpu = "scissor"
        elif hand == "scissor":
            cpu = "paper"
        elif hand == "paper":
            cpu = "rock"
    else:
        # 通常モード：リストの中からランダムに選ぶ
        cpu = random.choice(["rock", "scissor", "paper"])

    # プレイヤーの勝利判定フラグ
    is_win = False

    # じゃんけん処理
    if hand == cpu:
        result_message = "あいこ"
    else:
        if hand == "rock":
            if cpu == "scissor":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "scissor":
            if cpu == "paper":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "paper":
            if cpu == "rock":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        else:
            result_message = "後出しはダメです。"

    # 渡したいデータを先に定義しておいてもいいし、テンプレートを先に作っておいても良い
    return render_template('janken_play.html',
            result_message=result_message,
            name=name,
            hand=hand,
            cpu=cpu,
            is_win=is_win)


# 4. 占いアプリの入力フォーム
@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')


# 5. 占いデータ送信先と占い結果表示画面
@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    name = request.form.get("name", "")
    birthday = request.form.get("birthday", "")

    is_invalid = False
    birthday_dt = None

    # 名前が未入力かチェック（空白のみも未入力として扱う）
    if not name or not name.strip():
        is_invalid = True

    # 生年月日が未入力、または日付形式に変換できないかチェック
    if not birthday or not birthday.strip():
        is_invalid = True
    else:
        try:
            birthday_dt = datetime.strptime(birthday.strip(), "%Y-%m-%d")
        except ValueError:
            is_invalid = True

    if is_invalid:
        # 入力不備がある場合は結果を1とし、指定メッセージを設定
        fortune_rank = 1
        fortune_title = "占い結果：1"
        fortune_message = "入力不備で占えませんでした"
    else:
        # 1. 現在日付をyyyyMMdd形式で数値化
        today_num = int(datetime.now().strftime("%Y%m%d"))

        # 2. 生年月日をyyyyMMdd形式で数値化
        birthday_num = int(birthday_dt.strftime("%Y%m%d"))

        # 3. 現在日付から生年月日を減算し、結果の絶対値を算出
        diff_abs = abs(today_num - birthday_num)

        # 4. 減算結果の絶対値と名前の文字数を掛け算
        calc_value = diff_abs * len(name)

        # 5. 掛け算結果を5で割った余りをインデックスとしてリストから要素を取得
        fortune_list = [5, 1, 3, 2, 4]
        index = calc_value % 5
        fortune_rank = fortune_list[index]

        # 6. 1〜5の5段階に対応するタイトルとメッセージ
        fortune_data = {
            5: ("占い結果：5（大吉）", "何をやってもうまくいく最高の1日です！新しいことに挑戦してみましょう。"),
            4: ("占い結果：4（中吉）", "とても良い運気です。周りの人との会話に幸運のヒントが隠れています。"),
            3: ("占い結果：3（吉）", "穏やかで安定した1日になりそう。焦らずマイペースに過ごすのが吉です。"),
            2: ("占い結果：2（小吉）", "ちょっとしたうっかりミスに注意。確認をいつもより丁寧に行いましょう。"),
            1: ("占い結果：1（凶）", "無理は禁物の日です。今日はゆっくり休んでエネルギーを充電しましょう。")
        }
        fortune_title, fortune_message = fortune_data[fortune_rank]

    display_name = name if name and name.strip() else "未入力"
    display_birthday = birthday if birthday and birthday.strip() else "未入力"

    return render_template('uranai_play.html',
            name=display_name,
            birthday=display_birthday,
            fortune_rank=fortune_rank,
            fortune_title=fortune_title,
            fortune_message=fortune_message,
            is_invalid=is_invalid)


if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="0.0.0.0", port=8888, debug=True)