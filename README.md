# 이미지 슬라이스 도구 (Image Slicer)

배경색 기준선을 감지하여 이미지를 자동으로 분할하는 도구입니다. 파워포인트나 프레젠테이션 캡처 이미지를 개별 슬라이드로 분리할 때 유용합니다.

## 주요 기능

- **자동 분할**: 배경색(0,0 위치)과 동일한 색상의 가로/세로 선을 감지하여 자동 분할
- **방향 선택**: 세로 분할(|a|b|) 또는 가로 분할(―a―b―) 선택 가능
- **배경 트리밍**: 불필요한 배경색 영역 자동 제거
- **일괄 처리**: 폴더 내 모든 이미지 한 번에 처리
- **GUI/CLI**: 그래픽 인터페이스와 명령줄 인터페이스 모두 제공

## 설치

### 1. Python 설치 (3.8 이상)
- [Python 공식 사이트](https://www.python.org/downloads/)에서 다운로드

### 2. 필요 패키지 설치
```bash
pip install -r requirements.txt
```

또는 개별 설치:
```bash
pip install opencv-python numpy Pillow
```

## 사용법

### GUI 버전 (slice_gui.py)

```bash
python slice_gui.py
```

#### GUI 기능:
- **파일 선택**: 단일 이미지 파일 선택
- **폴더 선택**: 폴더 내 모든 이미지 일괄 처리
- **분할 방향**: 
  - 세로 분할: 가로로 긴 이미지를 세로선 기준으로 분할
  - 가로 분할: 세로로 긴 이미지를 가로선 기준으로 분할
- **배경색 트리밍**: 자동으로 불필요한 배경 제거
- **최소 선 너비/높이**: 감지할 선의 최소 크기 설정

### CLI 버전 (simple_slice.py)

#### 기본 사용법 (세로 분할)
```bash
python simple_slice.py image.png
```

#### 가로 분할
```bash
python simple_slice.py image.png -d horizontal
```

#### 출력 디렉토리 지정
```bash
python simple_slice.py image.png -o output_folder
```

#### 옵션 조합
```bash
python simple_slice.py image.png -o results -d horizontal
```

### CLI 옵션:
- `-d, --direction`: 분할 방향 (`vertical` 또는 `horizontal`, 기본값: `vertical`)
- `-o, --output`: 출력 디렉토리 (기본값: `output`)

## 동작 원리

1. **배경색 감지**: 이미지의 (0,0) 위치 픽셀을 배경색으로 설정
2. **선 감지**: 배경색과 정확히 일치하는 전체 너비/높이의 선을 찾음
3. **영역 분할**: 감지된 선 사이의 영역을 개별 이미지로 저장
4. **트리밍**: 선택 시 불필요한 배경색 영역 제거

## 예제

### 세로 분할 (가로로 긴 이미지)
```
입력:  |----A----|----B----|
출력:  A.png, B.png
```

### 가로 분할 (세로로 긴 이미지)
```
입력:  ―
       A
       ―
       B
       ―
출력:  A.png, B.png
```

## 지원 형식

- PNG
- JPG/JPEG
- BMP
- TIFF

## 문제 해결

### "이미지를 읽을 수 없습니다" 오류
- 파일 경로에 한글이나 특수문자가 있는지 확인
- 이미지 파일이 손상되지 않았는지 확인

### 분할이 제대로 되지 않는 경우
- 배경색이 일정한지 확인 (압축으로 인한 색상 변화 주의)
- 최소 선 너비/높이 값 조정
- 이미지 가장자리(0,0)가 실제 배경색인지 확인

### GUI가 실행되지 않는 경우
- Python에 tkinter가 포함되어 있는지 확인
- macOS: `brew install python-tk`
- Ubuntu/Debian: `sudo apt-get install python3-tk`

## 라이센스

MIT License