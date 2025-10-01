#!/usr/bin/env python3
import tkinter as tk
from tkinter import filedialog, ttk
import cv2
import numpy as np
import os
from pathlib import Path
import threading

class ImageSlicerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("이미지 세로 분할 도구")
        self.root.geometry("600x500")
        
        # 메인 프레임
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 입력 선택 프레임
        input_frame = ttk.LabelFrame(main_frame, text="입력 선택", padding="10")
        input_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # 파일 선택 버튼
        self.file_btn = ttk.Button(input_frame, text="파일 선택", command=self.select_file)
        self.file_btn.grid(row=0, column=0, padx=5)
        
        # 폴더 선택 버튼
        self.folder_btn = ttk.Button(input_frame, text="폴더 선택", command=self.select_folder)
        self.folder_btn.grid(row=0, column=1, padx=5)
        
        # 선택된 경로 표시
        self.path_var = tk.StringVar(value="선택된 파일/폴더가 없습니다")
        self.path_label = ttk.Label(input_frame, textvariable=self.path_var)
        self.path_label.grid(row=1, column=0, columnspan=2, pady=10)
        
        # 출력 폴더 프레임
        output_frame = ttk.LabelFrame(main_frame, text="출력 설정", padding="10")
        output_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # 출력 폴더 입력
        ttk.Label(output_frame, text="출력 폴더:").grid(row=0, column=0, sticky=tk.W)
        self.output_var = tk.StringVar(value="output")
        self.output_entry = ttk.Entry(output_frame, textvariable=self.output_var, width=40)
        self.output_entry.grid(row=0, column=1, padx=5)
        
        # 출력 폴더 선택 버튼
        self.output_btn = ttk.Button(output_frame, text="찾아보기", command=self.select_output)
        self.output_btn.grid(row=0, column=2)
        
        # 옵션 프레임
        option_frame = ttk.LabelFrame(main_frame, text="옵션", padding="10")
        option_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # 분할 방향 선택
        direction_frame = ttk.Frame(option_frame)
        direction_frame.grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        ttk.Label(direction_frame, text="분할 방향:").grid(row=0, column=0, sticky=tk.W)
        self.direction_var = tk.StringVar(value="vertical")
        
        self.vertical_radio = ttk.Radiobutton(direction_frame, text="세로 분할 (|a|b|)", 
                                            variable=self.direction_var, value="vertical",
                                            command=self.update_direction_options)
        self.vertical_radio.grid(row=0, column=1, padx=10)
        
        self.horizontal_radio = ttk.Radiobutton(direction_frame, text="가로 분할 (―a―b―)", 
                                              variable=self.direction_var, value="horizontal",
                                              command=self.update_direction_options)
        self.horizontal_radio.grid(row=0, column=2, padx=10)
        
        # 배경색 트리밍 옵션
        self.trim_var = tk.BooleanVar(value=True)
        self.trim_check = ttk.Checkbutton(option_frame, text="배경색 트리밍", 
                                          variable=self.trim_var)
        self.trim_check.grid(row=1, column=0, sticky=tk.W)
        self.trim_label = ttk.Label(option_frame, text="(상하 트리밍)")
        self.trim_label.grid(row=1, column=1, sticky=tk.W)
        
        # 최소 선 너비/높이
        self.min_size_label = ttk.Label(option_frame, text="최소 세로선 너비:")
        self.min_size_label.grid(row=2, column=0, sticky=tk.W)
        self.min_width_var = tk.IntVar(value=10)
        self.min_width_spin = ttk.Spinbox(option_frame, from_=5, to=50, 
                                          textvariable=self.min_width_var, width=10)
        self.min_width_spin.grid(row=2, column=1, sticky=tk.W)
        
        # 변환 버튼
        self.convert_btn = ttk.Button(main_frame, text="변환 시작", 
                                      command=self.start_conversion, state="disabled")
        self.convert_btn.grid(row=3, column=0, columnspan=2, pady=20)
        
        # 진행 상황
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, 
                                           maximum=100, length=400)
        self.progress_bar.grid(row=4, column=0, columnspan=2, pady=5)
        
        # 상태 표시
        self.status_var = tk.StringVar(value="대기 중...")
        self.status_label = ttk.Label(main_frame, textvariable=self.status_var)
        self.status_label.grid(row=5, column=0, columnspan=2, pady=5)
        
        # 로그 텍스트
        log_frame = ttk.LabelFrame(main_frame, text="로그", padding="5")
        log_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        
        self.log_text = tk.Text(log_frame, height=10, width=70)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 스크롤바
        scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.log_text.config(yscrollcommand=scrollbar.set)
        
        # 선택된 파일/폴더
        self.selected_path = None
        self.is_folder = False
        
    def update_direction_options(self):
        """방향 선택에 따라 옵션 텍스트 업데이트"""
        if self.direction_var.get() == "vertical":
            self.trim_label.config(text="(상하 트리밍)")
            self.min_size_label.config(text="최소 세로선 너비:")
        else:
            self.trim_label.config(text="(좌우 트리밍)")
            self.min_size_label.config(text="최소 가로선 높이:")
        
    def log(self, message):
        """로그 메시지 추가"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()
        
    def get_desktop_path(self):
        """바탕화면 경로 가져오기"""
        home = Path.home()
        # macOS
        desktop = home / "Desktop"
        if desktop.exists():
            return str(desktop)
        # Windows
        desktop = home / "OneDrive" / "바탕 화면"
        if desktop.exists():
            return str(desktop)
        desktop = home / "바탕 화면"
        if desktop.exists():
            return str(desktop)
        # 기본값
        return str(home)
    
    def select_file(self):
        """파일 선택"""
        filename = filedialog.askopenfilename(
            title="이미지 파일 선택",
            initialdir=self.get_desktop_path(),
            filetypes=[("이미지 파일", "*.png *.jpg *.jpeg *.bmp *.tiff")]
        )
        if filename:
            self.selected_path = filename
            self.is_folder = False
            self.path_var.set(f"파일: {os.path.basename(filename)}")
            self.convert_btn["state"] = "normal"
            self.log(f"파일 선택됨: {filename}")
            
    def select_folder(self):
        """폴더 선택"""
        foldername = filedialog.askdirectory(
            title="폴더 선택",
            initialdir=self.get_desktop_path()
        )
        if foldername:
            self.selected_path = foldername
            self.is_folder = True
            self.path_var.set(f"폴더: {os.path.basename(foldername)}")
            self.convert_btn["state"] = "normal"
            self.log(f"폴더 선택됨: {foldername}")
            
    def select_output(self):
        """출력 폴더 선택"""
        foldername = filedialog.askdirectory(
            title="출력 폴더 선택",
            initialdir=self.get_desktop_path()
        )
        if foldername:
            self.output_var.set(foldername)
            
    def find_vertical_lines(self, image, bg_color, min_width):
        """이미지 전체 높이에 걸친 배경색 세로 선만 찾기"""
        height, width = image.shape[:2]
        
        vertical_lines = []
        in_line = False
        start_x = 0
        
        for x in range(width):
            col = image[:, x]
            is_full_height_bg_line = np.all(np.all(col == bg_color, axis=1))
            
            if is_full_height_bg_line and not in_line:
                in_line = True
                start_x = x
            elif not is_full_height_bg_line and in_line:
                in_line = False
                if x - start_x >= min_width:
                    vertical_lines.append((start_x, x))
        
        if in_line and width - start_x >= min_width:
            vertical_lines.append((start_x, width))
        
        return vertical_lines
    
    def find_horizontal_lines(self, image, bg_color, min_height):
        """이미지 전체 너비에 걸친 배경색 가로 선만 찾기"""
        height, width = image.shape[:2]
        
        horizontal_lines = []
        in_line = False
        start_y = 0
        
        for y in range(height):
            row = image[y, :]
            is_full_width_bg_line = np.all(np.all(row == bg_color, axis=1))
            
            if is_full_width_bg_line and not in_line:
                in_line = True
                start_y = y
            elif not is_full_width_bg_line and in_line:
                in_line = False
                if y - start_y >= min_height:
                    horizontal_lines.append((start_y, y))
        
        if in_line and height - start_y >= min_height:
            horizontal_lines.append((start_y, height))
        
        return horizontal_lines
    
    def find_content_area(self, image, bg_color):
        """상하 배경색 영역을 제외한 컨텐츠 영역 찾기"""
        height, width = image.shape[:2]
        
        top = 0
        for y in range(height):
            row = image[y, :]
            if not np.all(np.all(row == bg_color, axis=1)):
                top = y
                break
        
        bottom = height
        for y in range(height-1, -1, -1):
            row = image[y, :]
            if not np.all(np.all(row == bg_color, axis=1)):
                bottom = y + 1
                break
        
        return top, bottom
    
    def process_image(self, image_path, output_dir):
        """이미지 처리"""
        try:
            image = cv2.imread(image_path)
            if image is None:
                self.log(f"❌ 이미지를 읽을 수 없음: {image_path}")
                return False
            
            height, width = image.shape[:2]
            self.log(f"이미지 크기: {width}x{height}")
            
            bg_color = image[0, 0]
            self.log(f"배경색: BGR={bg_color}")
            
            direction = self.direction_var.get()
            base_name = Path(image_path).stem
            
            if direction == "vertical":
                # 세로 분할
                # 상하 트리밍
                if self.trim_var.get():
                    top, bottom = self.find_content_area(image, bg_color)
                    if top > 0 or bottom < height:
                        self.log(f"상하 트리밍: 위 {top}px, 아래 {height-bottom}px")
                        image = image[top:bottom, :]
                        height = bottom - top
                
                # 세로선 찾기
                min_width = self.min_width_var.get()
                vertical_lines = self.find_vertical_lines(image, bg_color, min_width)
                self.log(f"찾은 세로선: {len(vertical_lines)}개")
                
                # 슬라이드 영역 결정
                slide_regions = []
                
                if vertical_lines:
                    if vertical_lines[0][0] > 50:
                        slide_regions.append((0, vertical_lines[0][0]))
                    
                    for i in range(len(vertical_lines) - 1):
                        start = vertical_lines[i][1]
                        end = vertical_lines[i + 1][0]
                        if end - start > 50:
                            slide_regions.append((start, end))
                    
                    if width - vertical_lines[-1][1] > 50:
                        slide_regions.append((vertical_lines[-1][1], width))
                else:
                    slide_regions.append((0, width))
                
                # 슬라이드 저장
                for idx, (start_x, end_x) in enumerate(slide_regions):
                    slide = image[:, start_x:end_x]
                    output_path = os.path.join(output_dir, f"{base_name}_{idx+1:02d}.png")
                    cv2.imwrite(output_path, slide)
                    self.log(f"✅ 저장됨: {output_path} ({slide.shape[1]}x{slide.shape[0]})")
                    
            else:  # horizontal
                # 가로 분할
                # 좌우 트리밍
                if self.trim_var.get():
                    left = 0
                    right = width
                    for x in range(width):
                        col = image[:, x]
                        if not np.all(np.all(col == bg_color, axis=1)):
                            left = x
                            break
                    for x in range(width-1, -1, -1):
                        col = image[:, x]
                        if not np.all(np.all(col == bg_color, axis=1)):
                            right = x + 1
                            break
                    
                    if left > 0 or right < width:
                        self.log(f"좌우 트리밍: 왼쪽 {left}px, 오른쪽 {width-right}px")
                        image = image[:, left:right]
                        width = right - left
                
                # 가로선 찾기
                min_height = self.min_width_var.get()  # 동일한 변수 사용
                horizontal_lines = self.find_horizontal_lines(image, bg_color, min_height)
                self.log(f"찾은 가로선: {len(horizontal_lines)}개")
                
                # 슬라이드 영역 결정
                slide_regions = []
                
                if horizontal_lines:
                    if horizontal_lines[0][0] > 50:
                        slide_regions.append((0, horizontal_lines[0][0]))
                    
                    for i in range(len(horizontal_lines) - 1):
                        start = horizontal_lines[i][1]
                        end = horizontal_lines[i + 1][0]
                        if end - start > 50:
                            slide_regions.append((start, end))
                    
                    if height - horizontal_lines[-1][1] > 50:
                        slide_regions.append((horizontal_lines[-1][1], height))
                else:
                    slide_regions.append((0, height))
                
                # 슬라이드 저장
                for idx, (start_y, end_y) in enumerate(slide_regions):
                    slide = image[start_y:end_y, :]
                    output_path = os.path.join(output_dir, f"{base_name}_{idx+1:02d}.png")
                    cv2.imwrite(output_path, slide)
                    self.log(f"✅ 저장됨: {output_path} ({slide.shape[1]}x{slide.shape[0]})")
            
            return True
            
        except Exception as e:
            self.log(f"❌ 오류 발생: {str(e)}")
            return False
    
    def convert_worker(self):
        """변환 작업 스레드"""
        output_dir = self.output_var.get()
        Path(output_dir).mkdir(exist_ok=True)
        
        if self.is_folder:
            # 폴더 내 모든 이미지 파일 찾기
            image_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff'}
            image_files = []
            
            for file in Path(self.selected_path).iterdir():
                if file.suffix.lower() in image_extensions:
                    image_files.append(str(file))
            
            if not image_files:
                self.status_var.set("이미지 파일을 찾을 수 없습니다")
                return
            
            self.log(f"\n총 {len(image_files)}개의 이미지를 찾았습니다")
            
            # 각 파일 처리
            for i, image_path in enumerate(image_files):
                self.status_var.set(f"처리 중: {os.path.basename(image_path)}")
                self.progress_var.set((i / len(image_files)) * 100)
                
                self.log(f"\n[{i+1}/{len(image_files)}] {os.path.basename(image_path)}")
                self.process_image(image_path, output_dir)
            
            self.progress_var.set(100)
            self.status_var.set(f"완료! {len(image_files)}개 파일 처리됨")
            
        else:
            # 단일 파일 처리
            self.status_var.set("처리 중...")
            self.progress_var.set(50)
            
            success = self.process_image(self.selected_path, output_dir)
            
            self.progress_var.set(100)
            if success:
                self.status_var.set("완료!")
            else:
                self.status_var.set("오류 발생")
        
        self.convert_btn["state"] = "normal"
    
    def start_conversion(self):
        """변환 시작"""
        self.convert_btn["state"] = "disabled"
        self.progress_var.set(0)
        self.log("\n=== 변환 시작 ===")
        
        # 별도 스레드에서 실행
        thread = threading.Thread(target=self.convert_worker)
        thread.daemon = True
        thread.start()

def main():
    root = tk.Tk()
    app = ImageSlicerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()