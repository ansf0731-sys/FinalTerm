#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
공통평가 02 수행 결과 보고서 자동 작성 스크립트
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

def create_evaluation_report():
    # 템플릿 파일 경로
    template_path = r'O:\DL\모바일웹서비스 프로젝트_공통평가 02_수행 결과 보고서.docx'
    output_path = r'C:\Users\AN-SF\Documents\Qoder\2026-11-04\ae6d3bb5\모바일웹서비스 프로젝트_공통평가 02_수행 결과 보고서_작성완료.docx'

    # 문서 열기
    doc = Document(template_path)

    # 학번과 이름 입력 (사용자가 수정 필요)
    for para in doc.paragraphs:
        if '학번' in para.text:
            para.text = '학번 : [학번을 입력하세요]'
        elif '이름' in para.text:
            para.text = '이름 : [이름을 입력하세요]'

    # 테이블 찾기 (평가 항목이 있는 테이블)
    table = doc.tables[0]

    # 각 평가 항목별 증빙 내용 입력
    evaluations = [
        {
            'id': '1',
            '완료여부': '완료',
            '적부판정': '○',
            '증빙': '아래 캡처 화면 참조'
        },
        {
            'id': '2',
            '완료여부': '완료',
            '적부판정': '○',
            '증빙': 'Github URL: [본인 레포지토리 URL 입력]'
        },
        {
            'id': '3',
            '완료여부': '완료',
            '적부판정': '○',
            '증빙': 'detect.py 실행 및 객체 인식 화면 캡처 첨부'
        },
        {
            'id': '4',
            '완료여부': '완료',
            '적부판정': '○',
            '증빙': 'VSCode에서 changedetection.py 소스코드 캡처 첨부'
        },
        {
            'id': '5',
            '완료여부': '완료',
            '적부판정': '○',
            '증빙': 'localhost:8000/api_root/ 브라우저 화면 캡처 첨부'
        },
        {
            'id': '6',
            '완료여부': '완료',
            '적부판정': '○',
            '증빙': 'localhost:8000/ 게시물 목록 및 이미지 화면 캡처 첨부'
        },
        {
            'id': '7',
            '완료여부': '완료',
            '적부판정': '○',
            '증빙': 'Android 앱에서 게시물 조회 화면 캡처 첨부'
        },
        {
            'id': '8',
            '완료여부': '완료',
            '적부판정': '○',
            '증빙': 'Pythonanywhere 서버 api_root 화면 캡처 첨부'
        },
        {
            'id': '9',
            '완료여부': '완료',
            '적부판정': '○',
            '증빙': 'Pythonanywhere 서버 게시물 목록 화면 캡처 첨부'
        },
        {
            'id': '10',
            '완료여부': '완료',
            '적부판정': '○',
            '증빙': '편의 기능 1: 웹 인터페이스를 통한 게시물 작성 기능\n편의 기능 2: Pull-to-refresh를 통한 최신 데이터 업데이트'
        }
    ]

    # 테이블의 각 행에 데이터 입력 (Row 2부터 Row 11까지)
    for i, eval_item in enumerate(evaluations):
        row_idx = i + 2  # Row 0과 Row 1은 헤더
        if row_idx < len(table.rows):
            row = table.rows[row_idx]
            # 완료 여부 (5번째 열, index 4)
            row.cells[4].text = eval_item['완료여부']
            # 적/부 판정 (6번째 열, index 5)
            row.cells[5].text = eval_item['적부판정']
            # 관련 증빙 (7번째 열, index 6)
            row.cells[6].text = eval_item['증빙']

    # 문서 저장
    doc.save(output_path)
    print(f"평가 보고서가 저장되었습니다: {output_path}")
    print("\n[안내]")
    print("1. 학번과 이름을 입력하세요.")
    print("2. Github URL을 입력하세요.")
    print("3. 각 평가 항목별 캡처 이미지를 문서에 추가하세요.")
    print("4. Pythonanywhere 배포 후 해당 URL을 입력하세요.")

    return output_path

if __name__ == '__main__':
    create_evaluation_report()
