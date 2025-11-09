# test.py
# 1) 處理一整段錄音（檔案）
# 2) 準即時麥克風轉寫（錄音也會存成 wav）
# 0) 結束

import os
import sys
import queue
import datetime

import whisper
from whisper.audio import SAMPLE_RATE, N_SAMPLES  # N_SAMPLES = 30 秒音訊長度

# 準即時模式需要這兩個；沒裝也能先跑離線模式
try:
    import sounddevice as sd
    import numpy as np
except Exception:
    sd = None
    np = None


# ---------- 工具：語言偵測（檔案） ----------
def detect_language_file(path: str) -> str:
    model = whisper.load_model("small")
    audio = whisper.load_audio(path)
    audio = whisper.pad_or_trim(audio, length=N_SAMPLES)
    mel = whisper.log_mel_spectrogram(audio).to(model.device)
    _, probs = model.detect_language(mel)
    lang = max(probs, key=probs.get)
    print(f"[語言偵測] 偵測為 {lang} (信心 {probs[lang]:.3f})")
    return lang


# ---------- 工具：語言偵測（麥克風的短片段） ----------
def detect_language_chunk(chunk: "np.ndarray", sr: int = SAMPLE_RATE) -> str:
    model = whisper.load_model("small")
    padded = whisper.pad_or_trim(chunk, length=N_SAMPLES)
    mel = whisper.log_mel_spectrogram(padded).to(model.device)
    _, probs = model.detect_language(mel)
    lang = max(probs, key=probs.get)
    print(f"[語言偵測] 偵測為 {lang} (來自麥克風)")
    return lang


# ---------- 模式 1：整段錄音 ----------
def offline_mode():
    audio_path = input("請輸入要辨識的音訊路徑，例如 Jumping Machine.mp3：\n> ").strip('"').strip()
    if not audio_path:
        print("未輸入檔案路徑，結束。")
        return
    if not os.path.exists(audio_path):
        print(f"[錯誤] 找不到檔案：{audio_path}")
        return

    lang = detect_language_file(audio_path)

    if lang == "en":
        print("[info] 偵測為英文，嘗試載入 small.en ...")
        try:
            model = whisper.load_model("small.en")
            res = model.transcribe(audio_path, language="en", fp16=False)
        except Exception as e:
            print(f"[warn] small.en 載入失敗，改用 multilingual small，原因：{e}")
            model = whisper.load_model("small")
            res = model.transcribe(audio_path, language="en", fp16=False)
    else:
        print("[info] 偵測為非英文，載入 multilingual small ...")
        model = whisper.load_model("small")
        res = model.transcribe(audio_path, language=lang, fp16=False)

    text = res["text"]
    print("\n===== 辨識結果 =====")
    print(text)

    out_path = os.path.splitext(audio_path)[0] + ".whisper.txt"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"[done] 已輸出到：{out_path}")


# ---------- 模式 2：準即時錄音並保存 ----------
def stream_mode():
    if sd is None or np is None:
        print("[錯誤] 準即時模式需要 sounddevice、numpy，請先安裝：pip install sounddevice numpy")
        return

    import soundfile as sf  # 用來寫 wav

    samplerate = SAMPLE_RATE

    # 1) 先錄 5 秒做語言偵測
    print("[info] 先錄 5 秒做語言偵測，請開始說話...")
    init_audio = sd.rec(int(5 * samplerate), samplerate=samplerate,
                        channels=1, dtype="float32")
    sd.wait()
    init_audio = init_audio.flatten()
    lang = detect_language_chunk(init_audio, sr=samplerate)

    # 2) 根據語言載入模型
    if lang == "en":
        print("[info] 偵測為英文，載入 small.en ...")
        model = whisper.load_model("small.en")
        fixed_lang = "en"
    else:
        print("[info] 偵測為非英文，載入 multilingual small ...")
        model = whisper.load_model("small")
        fixed_lang = lang

    # 3) 準即時參數
    block_ms = 30
    chunk_sec = 3.0
    overlap_sec = 0.5

    q = queue.Queue()
    buff = np.zeros(0, dtype=np.float32)
    blocksize = int(samplerate * (block_ms / 1000.0))
    chunk_len = int(chunk_sec * samplerate)
    overlap_len = int(overlap_sec * samplerate)

    # 用來收所有錄到的音
    recorded_blocks = []

    def callback(indata, frames, time_, status):
        if status:
            print(status, file=sys.stderr)
        q.put(indata.copy())
        recorded_blocks.append(indata.copy())

    start_ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_wav = f"recording_{start_ts}.wav"

    print("[info] 進入準即時轉寫，按 Ctrl+C 結束。")
    try:
        with sd.InputStream(samplerate=samplerate,
                            channels=1,
                            dtype="float32",
                            blocksize=blocksize,
                            callback=callback):
            while True:
                data = q.get()
                data = data.flatten()
                buff = np.concatenate([buff, data])
                if len(buff) >= chunk_len:
                    window = buff[:chunk_len]
                    buff = buff[chunk_len - overlap_len:]

                    res = model.transcribe(
                        window,
                        language=fixed_lang,
                        fp16=False,
                        temperature=0.0,
                        beam_size=5,
                        condition_on_previous_text=False,
                    )
                    txt = res.get("text", "").strip()
                    if txt:
                        print(txt)
    except KeyboardInterrupt:
        print("\n[info] 已停止，正在寫入錄音檔...")

    # 4) 寫檔
    if recorded_blocks:
        audio_all = np.concatenate(recorded_blocks, axis=0).flatten()
        print(f"[debug] 錄到的樣本數：{len(audio_all)}，最大值：{float(audio_all.max()):.4f}")
        sf.write(output_wav, audio_all, samplerate, subtype="PCM_16")
        print(f"[done] 錄音已保存：{output_wav}")
    else:
        print("[warn] 沒有錄到任何音訊，未輸出檔案。")


# ---------- 主選單 ----------
def main():
    while True:
        print("\n=== Whisper 語音辨識 ===")
        print("1) 處理一整段錄音（檔案）")
        print("2) 準即時麥克風轉寫（會保存音檔）")
        print("0) 結束")
        choice = input("請選擇：").strip()
        if choice == "1":
            offline_mode()
        elif choice == "2":
            stream_mode()
        elif choice == "0":
            print("結束。")
            break
        else:
            print("無效的選項，請再試一次。")


if __name__ == "__main__":
    main()
