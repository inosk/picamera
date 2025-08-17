import io
import time
from flask import Flask, Response, render_template
from picamera2 import Picamera2

app = Flask(__name__)

# カメラのグローバル変数を定義 (初期化は後で行う)
picam2 = None
video_config = None

def init_camera():
    """
    カメラを初期化するヘルパー関数
    """
    global picam2, video_config
    if picam2 is None:
        try:
            # Picamera2のインスタンスを作成
            picam2 = Picamera2()
            # ビデオ録画用にカメラを設定
            video_config = picam2.create_video_configuration(main={"size": (640, 480)})
            picam2.configure(video_config)
            # カメラのプレビューを開始
            picam2.start()
            print("カメラの初期化に成功しました。")
        except RuntimeError as e:
            print(f"カメラの初期化に失敗しました: {e}")
            picam2 = None

def generate_frames():
    """カメラからフレームをストリーミングするためのジェネレータ関数"""
    global picam2
    if picam2 is None:
        print("カメラが初期化されていません。")
        return

    while True:
        try:
            # カメラからフレームをキャプチャ
            buffer = io.BytesIO()
            picam2.capture_file(buffer, format='jpeg')
            frame_data = buffer.getvalue()

            # マルチパートフォーマットでフレームをyield
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_data + b'\r\n')
            # 望ましいフレームレートのために少し遅延を入れる
            time.sleep(0.05) # 0.05秒(20fps)

        except Exception as e:
            print(f"フレームの生成中にエラーが発生しました: {e}")
            break

@app.route('/')
def index():
    """メインページを返す"""
    # このエンドポイントにアクセスされた時点でカメラを初期化する
    init_camera()
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """ビデオストリームを返す"""
    if picam2 is None:
        return Response("カメラが見つからないか、初期化に失敗しました。", status=500)

    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    # アプリケーションをローカルネットワークでアクセス可能に実行
    # ここではデバッグモードをFalseに設定する
    app.run(host='0.0.0.0', port=5000, debug=False)

