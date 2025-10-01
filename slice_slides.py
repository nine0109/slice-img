#!/usr/bin/env python3
import cv2
import numpy as np
import os
from pathlib import Path
import argparse

def find_content_regions_by_background(image, bg_threshold=30, min_width=100):
    """배경색과 다른 컨텐츠 영역 찾기"""
    # 배경색은 (0,0) 위치의 색상
    bg_color = image[0, 0]
    height, width = image.shape[:2]
    
    # 세로 방향으로 스캔하여 배경색과 다른 영역 찾기
    content_regions = []
    in_content = False
    start_x = 0
    
    # 연속된 배경 영역을 찾아서 컨텐츠 영역 구분
    for x in range(0, width, 5):  # 5픽셀 간격으로 스캔하여 속도 향상
        # 현재 열의 색상 확인
        col = image[:, x]
        # 배경색과의 차이 계산
        color_diff = np.mean(np.abs(col - bg_color), axis=1)
        # 배경이 아닌 픽셀의 비율
        non_bg_ratio = np.mean(color_diff > bg_threshold)
        
        # 컨텐츠 영역 판단 (배경이 아닌 픽셀이 5% 이상)
        is_content = non_bg_ratio > 0.05
        
        if is_content and not in_content:
            in_content = True
            # 정확한 시작점 찾기
            for xx in range(max(0, x-5), x+1):
                col = image[:, xx]
                color_diff = np.mean(np.abs(col - bg_color), axis=1)
                if np.mean(color_diff > bg_threshold) > 0.05:
                    start_x = xx
                    break
        elif not is_content and in_content:
            in_content = False
            # 정확한 끝점 찾기
            end_x = x
            for xx in range(x, max(0, x-5), -1):
                col = image[:, xx]
                color_diff = np.mean(np.abs(col - bg_color), axis=1)
                if np.mean(color_diff > bg_threshold) > 0.05:
                    end_x = xx + 1
                    break
            # 최소 너비 체크
            if end_x - start_x >= min_width:
                content_regions.append((start_x, end_x))
    
    # 마지막 영역 처리
    if in_content and width - start_x >= min_width:
        content_regions.append((start_x, width))
    
    # 인접한 영역 병합 (200픽셀 이내)
    if len(content_regions) > 1:
        merged_regions = []
        current_start, current_end = content_regions[0]
        
        for start, end in content_regions[1:]:
            if start - current_end < 200:  # 200픽셀 이내면 병합
                current_end = end
            else:
                if current_end - current_start >= min_width:
                    merged_regions.append((current_start, current_end))
                current_start, current_end = start, end
        
        if current_end - current_start >= min_width:
            merged_regions.append((current_start, current_end))
        
        content_regions = merged_regions
    
    return content_regions

def find_vertical_gray_regions(image, bg_color=None, min_width=5, max_width=100):
    """세로 회색 선을 찾아서 x 좌표 리스트 반환"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    height, width = gray.shape
    
    # 배경색이 주어지지 않으면 (0,0) 위치 사용
    if bg_color is None:
        bg_gray = gray[0, 0]
    else:
        bg_gray = int(np.mean(bg_color))
    
    gray_regions = []
    in_gray_region = False
    start_x = 0
    
    for x in range(width):
        col = gray[:, x]
        # 세로선이 균일한 색상인지 체크
        std_dev = np.std(col)
        mean_val = np.mean(col)
        
        # 균일하고 배경색과 다른 회색선
        is_gray_line = (std_dev < 15 and  # 균일한 색상
                       abs(mean_val - bg_gray) > 20 and  # 배경과 다름
                       150 < mean_val < 250)  # 회색 범위
        
        if is_gray_line and not in_gray_region:
            in_gray_region = True
            start_x = x
        elif not is_gray_line and in_gray_region:
            in_gray_region = False
            region_width = x - start_x
            if min_width <= region_width <= max_width:
                gray_regions.append((start_x, x))
    
    # 마지막 영역 처리
    if in_gray_region:
        region_width = width - start_x
        if min_width <= region_width <= max_width:
            gray_regions.append((start_x, width))
    
    return gray_regions

def find_gray_regions(image, threshold=200, min_height=10, sample_width=100):
    """가로 회색 영역을 찾아서 y 좌표 리스트 반환"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    height, width = gray.shape
    
    gray_regions = []
    in_gray_region = False
    start_y = 0
    
    # 넓은 이미지의 경우 샘플링하여 처리
    if width > 5000:
        # 이미지 중앙과 양쪽에서 샘플링
        sample_indices = [width // 4, width // 2, 3 * width // 4]
        sample_width = min(sample_width, width // 10)
    else:
        sample_indices = None
    
    for y in range(height):
        if sample_indices:
            # 샘플링된 영역만 체크
            is_gray_row = True
            for x_center in sample_indices:
                x_start = max(0, x_center - sample_width // 2)
                x_end = min(width, x_center + sample_width // 2)
                sample = gray[y, x_start:x_end]
                if np.mean(sample > threshold) <= 0.9:
                    is_gray_row = False
                    break
        else:
            # 전체 행 체크
            row = gray[y, :]
            is_gray_row = np.mean(row > threshold) > 0.9
        
        if is_gray_row and not in_gray_region:
            in_gray_region = True
            start_y = y
        elif not is_gray_row and in_gray_region:
            in_gray_region = False
            if y - start_y >= min_height:
                gray_regions.append((start_y, y))
    
    # 마지막 영역 처리
    if in_gray_region and height - start_y >= min_height:
        gray_regions.append((start_y, height))
    
    return gray_regions

def slice_image(image_path, output_dir="output_slides"):
    """이미지를 슬라이드별로 분할"""
    # 절대 경로로 변환
    image_path = os.path.abspath(image_path)
    print(f"이미지 경로: {image_path}")
    
    # 파일 존재 확인
    if not os.path.exists(image_path):
        print(f"파일이 존재하지 않습니다: {image_path}")
        return
    
    # 이미지 읽기
    try:
        # 큰 이미지를 위한 플래그 설정
        image = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
        if image is None:
            print(f"이미지를 읽을 수 없습니다: {image_path}")
            print(f"파일 크기: {os.path.getsize(image_path)} bytes")
            return
        
        # BGR로 변환 (알파 채널이 있는 경우)
        if len(image.shape) == 3 and image.shape[2] == 4:
            image = cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)
        elif len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            
    except Exception as e:
        print(f"이미지 읽기 오류: {e}")
        return
    
    height, width = image.shape[:2]
    print(f"이미지 크기: {width}x{height}")
    
    # 매우 큰 이미지 경고
    if width > 10000 or height > 10000:
        print(f"경고: 매우 큰 이미지입니다. 처리에 시간이 걸릴 수 있습니다.")
    
    # 출력 디렉토리 생성
    Path(output_dir).mkdir(exist_ok=True)
    
    # 가로 회색 영역 찾기
    horizontal_gray_regions = find_gray_regions(image)
    print(f"찾은 가로 회색 영역: {len(horizontal_gray_regions)}개")
    
    # 배경색 정의
    bg_color = image[0, 0]
    print(f"배경색 (0,0): BGR={bg_color}")
    
    # 세로 회색 영역 찾기
    vertical_gray_regions = find_vertical_gray_regions(image, bg_color)
    print(f"찾은 세로 회색 영역: {len(vertical_gray_regions)}개")
    
    # 배경색 기반 컨텐츠 영역 찾기
    content_regions = find_content_regions_by_background(image)
    print(f"배경색 기반 컨텐츠 영역: {len(content_regions)}개")
    
    # 가로 슬라이드 영역 결정
    horizontal_slide_regions = []
    
    # 가로 회색 영역이 있는 경우 그 사이의 모든 영역을 슬라이드로 간주
    if horizontal_gray_regions:
        # 첫 번째 슬라이드: 이미지 시작 ~ 첫 번째 회색 영역 시작
        if horizontal_gray_regions[0][0] > 50:
            horizontal_slide_regions.append((0, horizontal_gray_regions[0][0]))
        
        # 중간 슬라이드들: 회색 영역 끝 ~ 다음 회색 영역 시작
        for i in range(len(horizontal_gray_regions) - 1):
            start_y = horizontal_gray_regions[i][1]
            end_y = horizontal_gray_regions[i + 1][0]
            
            if end_y - start_y > 50:  # 최소 높이 체크
                horizontal_slide_regions.append((start_y, end_y))
        
        # 마지막 슬라이드: 마지막 회색 영역 끝 ~ 이미지 끝
        last_gray_end = horizontal_gray_regions[-1][1]
        if height - last_gray_end > 50:
            horizontal_slide_regions.append((last_gray_end, height))
    else:
        # 가로 회색 영역이 없으면 전체 높이를 하나의 영역으로
        horizontal_slide_regions.append((0, height))
    
    # 세로 슬라이드 영역 결정 - 컨텐츠 영역 우선 사용
    vertical_slide_regions = []
    
    # 컨텐츠 영역이 있으면 그것을 사용
    if content_regions:
        vertical_slide_regions = content_regions
    elif vertical_gray_regions:
        # 컨텐츠 영역이 없으면 회색선 기반으로 분할
        current_x = 0
        
        for gray_start, gray_end in vertical_gray_regions:
            # 현재 위치부터 회색 영역 시작까지
            if gray_start - current_x > 50:  # 최소 너비 체크
                vertical_slide_regions.append((current_x, gray_start))
            current_x = gray_end
        
        # 마지막 회색 영역 이후부터 이미지 끝까지
        if width - current_x > 50:
            vertical_slide_regions.append((current_x, width))
    else:
        # 아무것도 없으면 전체 너비를 하나의 영역으로
        vertical_slide_regions.append((0, width))
    
    # 슬라이드 저장
    base_name = Path(image_path).stem
    
    # 디버깅 정보 출력
    if horizontal_gray_regions:
        print(f"\n가로 회색 영역 정보:")
        for i, (start, end) in enumerate(horizontal_gray_regions):
            print(f"  영역 {i+1}: y={start} ~ {end} (높이: {end-start})")
    
    if vertical_gray_regions:
        print(f"\n세로 회색 영역 정보:")
        for i, (start, end) in enumerate(vertical_gray_regions):
            print(f"  영역 {i+1}: x={start} ~ {end} (너비: {end-start})")
    
    if content_regions:
        print(f"\n배경색 기반 컨텐츠 영역:")
        for i, (start, end) in enumerate(content_regions):
            print(f"  컨텐츠 {i+1}: x={start} ~ {end} (너비: {end-start})")
    
    print(f"\n가로 슬라이드 영역: {len(horizontal_slide_regions)}개")
    for i, (start, end) in enumerate(horizontal_slide_regions):
        print(f"  가로 영역 {i+1}: y={start} ~ {end} (높이: {end-start})")
    
    print(f"\n세로 슬라이드 영역: {len(vertical_slide_regions)}개")
    for i, (start, end) in enumerate(vertical_slide_regions):
        print(f"  세로 영역 {i+1}: x={start} ~ {end} (너비: {end-start})")
    
    # 가로와 세로 영역의 교차점으로 개별 슬라이드 생성
    slide_count = 0
    for h_idx, (y_start, y_end) in enumerate(horizontal_slide_regions):
        for v_idx, (x_start, x_end) in enumerate(vertical_slide_regions):
            # 각 교차 영역을 잘라내기
            slide = image[y_start:y_end, x_start:x_end]
            
            # 순차적인 번호로 파일명 생성
            output_path = os.path.join(output_dir, f"{base_name}_{slide_count+1:02d}.png")
            
            cv2.imwrite(output_path, slide)
            print(f"저장됨: {output_path} (크기: {slide.shape[1]}x{slide.shape[0]})")
            slide_count += 1
    
    print(f"\n총 {slide_count}개의 슬라이드를 저장했습니다.")

def main():
    parser = argparse.ArgumentParser(description="파워포인트 슬라이드 캡쳐 이미지 자동 분할")
    parser.add_argument("image", help="입력 이미지 경로")
    parser.add_argument("-o", "--output", default="output_slides", help="출력 디렉토리 (기본값: output_slides)")
    parser.add_argument("-t", "--threshold", type=int, default=200, help="회색 판단 임계값 (기본값: 200)")
    
    args = parser.parse_args()
    
    slice_image(args.image, args.output)

if __name__ == "__main__":
    main()