# Whisper ASR 语音识别系统

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![OpenAI Whisper](https://img.shields.io/badge/OpenAI-Whisper-green.svg)](https://github.com/openai/whisper)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[English](#english) | [中文](#中文)

---

## 中文

### 📖 项目简介

这是一个基于 OpenAI Whisper 的智能语音识别系统，提供离线音频文件处理和准实时麦克风转写两种模式。系统具备自动语言检测功能，能够智能选择最适合的识别模型。

### ✨ 主要特性

- 🎯 **双模式支持**
  - 离线模式：处理完整音频文件（支持 MP3、WAV、M4A 等多种格式）
  - 准实时模式：麦克风实时转写并自动保存录音
- 🌍 **智能语言检测**
  - 自动识别音频语言
  - 根据语言自动选择最优模型（英文专用模型或多语言模型）
- 💾 **自动保存功能**
  - 离线模式：自动保存转写文本为 `.whisper.txt` 文件
  - 准实时模式：自动保存录音为 WAV 格式，带时间戳命名
- 🎤 **准实时转写**
  - 3 秒音频块处理
  - 0.5 秒重叠确保连贯性
  - 低延迟显示识别结果

### 🚀 快速开始

#### 环境要求

- Python 3.8 或更高版本
- Windows / macOS / Linux

#### 安装步骤

1. **克隆项目**

```bash
git clone https://github.com/yourusername/Whisper.git
cd Whisper
```

2. **安装依赖**

基础依赖（离线模式）：

```bash
pip install openai-whisper
```

完整依赖（包含准实时模式）：

```bash
pip install openai-whisper sounddevice numpy soundfile
```

或使用 requirements.txt：

```bash
pip install -r requirements.txt
```

3. **首次运行**

首次运行时，Whisper 会自动下载所需的模型文件（约 500MB）。

### 📋 使用说明

#### 运行程序

```bash
python asr.py
```

#### 功能菜单

程序启动后会显示以下选项：

```
=== Whisper 语音辨识 ===
1) 处理一整段录音（文件）
2) 准实时麦克风转写（会保存音档）
0) 结束
```

#### 模式 1：离线音频文件处理

1. 选择选项 `1`
2. 输入音频文件路径（支持拖拽文件到终端）
3. 系统会自动：
   - 检测音频语言
   - 加载最适合的模型
   - 进行语音识别
   - 保存结果到同名 `.whisper.txt` 文件

**示例：**

```bash
请输入要辨识的音讯路径，例如 Jumping Machine.mp3：
> audio/Shape of You.mp3

[语言侦测] 侦测为 en (信心 0.987)
[info] 侦测为英文，尝试载入 small.en ...

===== 辨识结果 =====
Shape of you, the club isn't the best place to find a lover...

[done] 已输出到：audio/Shape of You.whisper.txt
```

#### 模式 2：准实时麦克风转写

1. 选择选项 `2`
2. 系统会先录制 5 秒进行语言检测
3. 开始说话，系统会实时显示转写结果
4. 按 `Ctrl+C` 停止录音
5. 录音会自动保存为 `recording_YYYYMMDD_HHMMSS.wav`

**示例：**

```bash
[info] 先录 5 秒做语言侦测，请开始说话...
[语言侦测] 侦测为 zh (来自麦克风)
[info] 侦测为非英文，载入 multilingual small ...
[info] 进入准即时转写，按 Ctrl+C 结束。

今天天气真好
我们一起去公园吧
...

^C
[info] 已停止，正在写入录音档...
[done] 录音已保存：recording_20251109_143022.wav
```

### 📦 项目结构

```
Whisper/
│
├── asr.py                      # 主程序
├── README.md                   # 项目说明文档
├── requirements.txt            # 依赖列表
│
└── audio/                      # 音频文件目录（示例）
    ├── Jumping Machine.mp3
    └── Shape of You.mp3
```

### 🔧 配置说明

程序中可调整的参数（位于 `stream_mode()` 函数）：

| 参数          | 默认值 | 说明                     |
| ------------- | ------ | ------------------------ |
| `block_ms`    | 30     | 音频块大小（毫秒）       |
| `chunk_sec`   | 3.0    | 处理块长度（秒）         |
| `overlap_sec` | 0.5    | 重叠时间（秒），避免断句 |
| `temperature` | 0.0    | 采样温度，0 表示贪婪解码 |
| `beam_size`   | 5      | 束搜索大小               |

### 🎯 支持的音频格式

- MP3
- WAV
- M4A
- FLAC
- OGG
- 其他 ffmpeg 支持的格式

### ⚠️ 注意事项

1. **模型下载**：首次运行需要下载模型文件，请确保网络连接正常
2. **内存需求**：`small` 模型需要约 2GB 内存
3. **GPU 加速**：如需 GPU 加速，请安装对应的 CUDA 和 PyTorch GPU 版本
4. **麦克风权限**：准实时模式需要麦克风访问权限

### 🐛 常见问题

**Q: 提示找不到 `sounddevice` 模块？**  
A: 请安装准实时模式依赖：`pip install sounddevice numpy soundfile`

**Q: 识别速度很慢？**  
A: 可以尝试使用更小的模型（tiny/base）或启用 GPU 加速

**Q: 中文识别不准确？**  
A: 可以尝试使用更大的模型（medium/large），准确率会更高

**Q: 麦克风无法录音？**  
A: 检查系统麦克风权限设置，确保 Python 有访问麦克风的权限

### 📝 依赖项

```
openai-whisper>=20230314
sounddevice>=0.4.6
numpy>=1.24.0
soundfile>=0.12.1
```

### 🤝 贡献

欢迎提交 Issue 和 Pull Request！

### 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

### 🙏 致谢

- [OpenAI Whisper](https://github.com/openai/whisper) - 强大的语音识别模型
- 所有为开源社区做出贡献的开发者

---

## English

### 📖 Project Description

An intelligent speech recognition system based on OpenAI Whisper, offering both offline audio file processing and near-real-time microphone transcription modes. The system features automatic language detection and intelligently selects the most suitable recognition model.

### ✨ Key Features

- 🎯 **Dual Mode Support**
  - Offline Mode: Process complete audio files (supports MP3, WAV, M4A, and more)
  - Real-time Mode: Live microphone transcription with automatic recording save
- 🌍 **Smart Language Detection**
  - Automatic audio language recognition
  - Automatic optimal model selection based on language (English-specific or multilingual model)
- 💾 **Auto-Save Functionality**
  - Offline Mode: Auto-save transcription as `.whisper.txt` files
  - Real-time Mode: Auto-save recordings as WAV format with timestamp naming
- 🎤 **Near Real-time Transcription**
  - 3-second audio chunk processing
  - 0.5-second overlap ensures continuity
  - Low-latency result display

### 🚀 Quick Start

#### Requirements

- Python 3.8 or higher
- Windows / macOS / Linux

#### Installation

1. **Clone the repository**

```bash
git clone https://github.com/yourusername/Whisper.git
cd Whisper
```

2. **Install dependencies**

Basic dependencies (offline mode):

```bash
pip install openai-whisper
```

Full dependencies (including real-time mode):

```bash
pip install openai-whisper sounddevice numpy soundfile
```

Or use requirements.txt:

```bash
pip install -r requirements.txt
```

3. **First Run**

On first run, Whisper will automatically download required model files (~500MB).

### 📋 Usage

#### Run the Program

```bash
python asr.py
```

#### Menu Options

After starting, the program displays:

```
=== Whisper Speech Recognition ===
1) Process audio file
2) Real-time microphone transcription (saves recording)
0) Exit
```

#### Mode 1: Offline Audio File Processing

1. Select option `1`
2. Enter audio file path (supports drag-and-drop to terminal)
3. System will automatically:
   - Detect audio language
   - Load the most suitable model
   - Perform speech recognition
   - Save results to `.whisper.txt` file

**Example:**

```bash
Enter audio path to recognize, e.g., Jumping Machine.mp3:
> audio/Shape of You.mp3

[Language Detection] Detected as en (confidence 0.987)
[info] Detected English, loading small.en ...

===== Recognition Result =====
Shape of you, the club isn't the best place to find a lover...

[done] Output saved to: audio/Shape of You.whisper.txt
```

#### Mode 2: Real-time Microphone Transcription

1. Select option `2`
2. System records 5 seconds for language detection
3. Start speaking, system displays real-time transcription
4. Press `Ctrl+C` to stop recording
5. Recording auto-saves as `recording_YYYYMMDD_HHMMSS.wav`

### 📦 Project Structure

```
Whisper/
│
├── asr.py                      # Main program
├── README.md                   # Documentation
├── requirements.txt            # Dependencies
│
└── audio/                      # Audio files directory (examples)
    ├── Jumping Machine.mp3
    └── Shape of You.mp3
```

### 🔧 Configuration

Adjustable parameters (in `stream_mode()` function):

| Parameter     | Default | Description                               |
| ------------- | ------- | ----------------------------------------- |
| `block_ms`    | 30      | Audio block size (milliseconds)           |
| `chunk_sec`   | 3.0     | Processing chunk length (seconds)         |
| `overlap_sec` | 0.5     | Overlap time (seconds) to avoid breaks    |
| `temperature` | 0.0     | Sampling temperature, 0 = greedy decoding |
| `beam_size`   | 5       | Beam search size                          |

### 🎯 Supported Audio Formats

- MP3
- WAV
- M4A
- FLAC
- OGG
- Other ffmpeg-supported formats

### ⚠️ Notes

1. **Model Download**: First run requires model download, ensure stable internet connection
2. **Memory Requirements**: `small` model requires ~2GB RAM
3. **GPU Acceleration**: For GPU support, install CUDA and PyTorch GPU version
4. **Microphone Permission**: Real-time mode requires microphone access permission

### 🐛 FAQ

**Q: Missing `sounddevice` module?**  
A: Install real-time dependencies: `pip install sounddevice numpy soundfile`

**Q: Recognition is slow?**  
A: Try smaller models (tiny/base) or enable GPU acceleration

**Q: Chinese recognition inaccurate?**  
A: Try larger models (medium/large) for better accuracy

**Q: Microphone not working?**  
A: Check system microphone permissions, ensure Python has microphone access

### 📝 Dependencies

```
openai-whisper>=20230314
sounddevice>=0.4.6
numpy>=1.24.0
soundfile>=0.12.1
```

### 🤝 Contributing

Issues and Pull Requests are welcome!

### 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file

### 🙏 Acknowledgments

- [OpenAI Whisper](https://github.com/openai/whisper) - Powerful speech recognition model
- All developers contributing to the open-source community

---

## 📧 Contact

If you have any questions or suggestions, feel free to open an issue!
