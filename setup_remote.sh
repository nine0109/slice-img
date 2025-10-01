#!/bin/bash

# GitHub 레포지토리 연결 스크립트
# 사용법: ./setup_remote.sh [your-github-username]

if [ -z "$1" ]; then
    echo "사용법: ./setup_remote.sh [GitHub 사용자명]"
    echo "예: ./setup_remote.sh yourusername"
    exit 1
fi

USERNAME=$1
REPO_NAME="image-slicer"

echo "GitHub 원격 레포지토리 추가 중..."
git remote add origin https://github.com/$USERNAME/$REPO_NAME.git

echo "브랜치 이름을 main으로 설정..."
git branch -M main

echo "원격 레포지토리로 푸시 중..."
git push -u origin main

echo "완료!"
echo "레포지토리 URL: https://github.com/$USERNAME/$REPO_NAME"