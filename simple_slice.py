#!/usr/bin/env python3
import cv2
import numpy as np
import os
from pathlib import Path
import argparse

def find_vertical_lines(image, bg_color, min_width=10):
    """이미지 전체 높이에 걸친 배경색 세로 선만 찾기"""
    height, width = image.shape[:2]
    
    vertical_lines = []
    in_line = False
    start_x = 0
    
    for x in range(width):
        # 현재 열이 전체 높이에 걸쳐 배경색인지 체크
        col = image[:, x]
        # 모든 픽셀이 배경색과 정확히 일치하는지 확인 (전체 높이)
        is_full_height_bg_line = np.all(np.all(col == bg_color, axis=1))
        
        if is_full_height_bg_line and not in_line:
            in_line = True
            start_x = x
        elif not is_full_height_bg_line and in_line:
            in_line = False
            if x - start_x >= min_width:
                vertical_lines.append((start_x, x))
    
    # 마지막 처리
    if in_line and width - start_x >= min_width:
        vertical_lines.append((start_x, width))
    
    return vertical_lines

def find_horizontal_lines(image, bg_color, min_height=10):
    """이미지 전체 너비에 걸친 배경색 가로 선만 찾기"""
    height, width = image.shape[:2]
    
    horizontal_lines = []
    in_line = False
    start_y = 0
    
    for y in range(height):
        # 현재 행이 전체 너비에 걸쳐 배경색인지 체크
        row = image[y, :]
        # 모든 픽셀이 배경색과 정확히 일치하는지 확인 (전체 너비)
        is_full_width_bg_line = np.all(np.all(row == bg_color, axis=1))
        
        if is_full_width_bg_line and not in_line:
            in_line = True
            start_y = y
        elif not is_full_width_bg_line and in_line:
            in_line = False
            if y - start_y >= min_height:
                horizontal_lines.append((start_y, y))
    
    # 마지막 처리
    if in_line and height - start_y >= min_height:
        horizontal_lines.append((start_y, height))
    
    return horizontal_lines

def find_content_area(image, bg_color):
    """상하 배경색 영역을 제외한 컨텐츠 영역 찾기"""
    height, width = image.shape[:2]
    
    # 위에서부터 배경색이 아닌 첫 행 찾기
    top = 0
    for y in range(height):
        row = image[y, :]
        if not np.all(np.all(row == bg_color, axis=1)):
            top = y
            break
    
    # 아래에서부터 배경색이 아닌 첫 행 찾기
    bottom = height
    for y in range(height-1, -1, -1):
        row = image[y, :]
        if not np.all(np.all(row == bg_color, axis=1)):
            bottom = y + 1
            break
    
    return top, bottom

def slice_image(image_path, output_dir="output", direction="vertical"):
    """이미지를 지정된 방향으로 분할
    
    Args:
        image_path: 입력 이미지 경로
        output_dir: 출력 디렉토리
        direction: 분할 방향 ("vertical" 또는 "horizontal")
    """
    # 이미지 읽기
    image = cv2.imread(image_path)
    if image is None:
        print(f"이미지를 읽을 수 없습니다: {image_path}")
        return
    
    height, width = image.shape[:2]
    print(f"이미지 크기: {width}x{height}")
    
    # 배경색 = (0,0) 위치
    bg_color = image[0, 0]
    print(f"배경색: BGR={bg_color}")
    
    # 출력 디렉토리 생성
    Path(output_dir).mkdir(exist_ok=True)
    base_name = Path(image_path).stem
    
    if direction == "vertical":
        # 세로 분할 (기존 방식)
        # 상하 배경색 영역 제거
        top, bottom = find_content_area(image, bg_color)
        if top > 0 or bottom < height:
            print(f"상하 트리밍: y={top}~{bottom} (제거: 위 {top}px, 아래 {height-bottom}px)")
            image = image[top:bottom, :]
            height = bottom - top
        
        # 세로 선 찾기
        vertical_lines = find_vertical_lines(image, bg_color)
        print(f"찾은 세로 선: {len(vertical_lines)}개")
        for i, (start, end) in enumerate(vertical_lines):
            print(f"  세로선 {i+1}: x={start}~{end} (너비: {end-start})")
        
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
            print(f"저장됨: {output_path} (크기: {slide.shape[1]}x{slide.shape[0]})")
        
    else:  # horizontal
        # 가로 분할
        # 좌우 배경색 영역 제거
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
            print(f"좌우 트리밍: x={left}~{right} (제거: 왼쪽 {left}px, 오른쪽 {width-right}px)")
            image = image[:, left:right]
            width = right - left
        
        # 가로 선 찾기
        horizontal_lines = find_horizontal_lines(image, bg_color)
        print(f"찾은 가로 선: {len(horizontal_lines)}개")
        for i, (start, end) in enumerate(horizontal_lines):
            print(f"  가로선 {i+1}: y={start}~{end} (높이: {end-start})")
        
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
            print(f"저장됨: {output_path} (크기: {slide.shape[1]}x{slide.shape[0]})")
    
    print(f"\n총 {len(slide_regions)}개의 파일로 저장했습니다.")

def main():
    parser = argparse.ArgumentParser(description="이미지 분할 도구")
    parser.add_argument("image", help="입력 이미지 경로")
    parser.add_argument("-o", "--output", default="output", help="출력 디렉토리")
    parser.add_argument("-d", "--direction", choices=["vertical", "horizontal"], 
                        default="vertical", 
                        help="분할 방향 (기본값: vertical)")
    
    args = parser.parse_args()
    
    print(f"분할 방향: {args.direction}")
    slice_image(args.image, args.output, args.direction)

if __name__ == "__main__":
    main()