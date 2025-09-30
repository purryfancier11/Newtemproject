


class MediaProcessor:
    """미디어 처리 클래스 (OCR, 음성인식 등)"""
    
    def __init__(self):
        self.setup_done = False
        self._setup_processors()
    
    def _setup_processors(self):
        """프로세서 설정"""
        try:
            # OCR 설정 (예: easyocr, tesseract 등)
            # 실제 구현시 필요한 라이브러리 임포트
            self.setup_done = True
            logger.info("MediaProcessor 초기화 완료")
        except Exception as e:
            logger.warning(f"MediaProcessor 초기화 실패: {e}")
    
    def ocr_image(self, image_path: str) -> str:
        """이미지 OCR 처리"""
        if not self.setup_done:
            return ""
        
        try:
            # 실제 OCR 구현
            # 예: easyocr, tesseract 등 사용
            logger.info(f"OCR 처리: {image_path}")
            return "OCR 결과 예시 텍스트"
        except Exception as e:
            logger.error(f"OCR 처리 실패: {e}")
            return ""
    
    def transcribe_video(self, video_path: str) -> str:
        """동영상 음성인식 처리"""
        if not self.setup_done:
            return ""
        
        try:
            # 실제 음성인식 구현
            # 예: whisper, speech_recognition 등 사용
            logger.info(f"음성인식 처리: {video_path}")
            return "음성인식 결과 예시 텍스트"
        except Exception as e:
            logger.error(f"음성인식 처리 실패: {e}")
            return ""


def main():
    """메인 실행 함수"""
    print("=== 뉴스 분석 엔진 ===")
    
    # 미디어 프로세서 초기화
    media_processor = MediaProcessor()
    
    # 분석 엔진 초기화
    analyzer = AnalysisEngine(media_processor)
    
    print(f"지원 언론사: {', '.join(analyzer.get_supported_outlets())}")
    
    while True:
        print("\n=== 메뉴 ===")
        print("1. 단일 기사 분석")
        print("2. 배치 분석 (여러 기사)")
        print("3. 저장된 결과 불러오기")
        print("4. 종합 보고서 생성")
        print("5. 종료")
        
        choice = input("\n선택하세요 (1-5): ").strip()
        
        try:
            if choice == '1':
                # 단일 기사 분석
                url = input("분석할 기사 URL을 입력하세요: ").strip()
                outlet = input("언론사를 입력하세요 (kbs/naver/yonhap): ").strip().lower()
                
                if outlet not in analyzer.get_supported_outlets():
                    print(f"지원하지 않는 언론사입니다. 지원: {analyzer.get_supported_outlets()}")
                    continue
                
                def progress_callback(msg):
                    print(f"  진행상황: {msg}")
                
                result = analyzer.run_single_article_analysis(url, outlet, progress_callback)
                
                print(f"\n=== 분석 결과 ===")
                print(f"제목: {result.title}")
                print(f"본문 길이: {len(result.main_text)}자")
                print(f"이미지: {len(result.image_paths)}개")
                print(f"동영상: {len(result.video_paths)}개")
                print(f"\nAI 분석 결과:\n{result.gemini_summary}")
                
                # 결과 저장 옵션
                save_choice = input("\n결과를 저장하시겠습니까? (y/n): ").strip().lower()
                if save_choice == 'y':
                    filename = analyzer.save_analysis_results([result])
                    print(f"저장 완료: {filename}")
            
            elif choice == '2':
                # 배치 분석
                outlet = input("언론사를 입력하세요 (kbs/naver/yonhap): ").strip().lower()
                max_count = int(input("분석할 기사 수를 입력하세요 (기본값: 5): ").strip() or "5")
                
                if outlet not in analyzer.get_supported_outlets():
                    print(f"지원하지 않는 언론사입니다. 지원: {analyzer.get_supported_outlets()}")
                    continue
                
                def batch_callback(msg):
                    print(f"배치 진행: {msg}")
                
                results = analyzer.run_batch_analysis(outlet, max_count, batch_callback)
                
                print(f"\n=== 배치 분석 완료 ===")
                print(f"성공적으로 분석된 기사: {len(results)}개")
                
                for i, result in enumerate(results, 1):
                    print(f"{i}. {result.title[:50]}...")
                
                # 결과 저장
                if results:
                    filename = analyzer.save_analysis_results(results)
                    print(f"결과 저장 완료: {filename}")
            
            elif choice == '3':
                # 저장된 결과 불러오기
                filename = input("불러올 파일명을 입력하세요: ").strip()
                
                try:
                    results = analyzer.load_analysis_results(filename)
                    print(f"\n=== 불러온 결과 ===")
                    print(f"기사 수: {len(results)}개")
                    
                    for i, result in enumerate(results, 1):
                        print(f"{i}. {result.title}")
                        print(f"   분석 시간: {result.scraped_at}")
                        print(f"   AI 분석: {result.gemini_summary[:100]}...")
                        print()
                        
                except Exception as e:
                    print(f"파일 불러오기 실패: {e}")
            
            elif choice == '4':
                # 종합 보고서 생성
                filename = input("분석 결과 파일명을 입력하세요: ").strip()
                
                try:
                    results = analyzer.load_analysis_results(filename)
                    
                    print("종합 보고서 생성 중...")
                    summary_report = analyzer.generate_summary_report(results)
                    
                    print(f"\n=== 종합 보고서 ===")
                    print(summary_report)
                    
                    # 보고서 저장
                    report_filename = f"summary_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                    with open(report_filename, 'w', encoding='utf-8') as f:
                        f.write(f"뉴스 분석 종합 보고서\n")
                        f.write(f"생성 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                        f.write(f"분석 대상: {len(results)}개 기사\n")
                        f.write("="*50 + "\n\n")
                        f.write(summary_report)
                    
                    print(f"\n종합 보고서 저장: {report_filename}")
                    
                except Exception as e:
                    print(f"종합 보고서 생성 실패: {e}")
            
            elif choice == '5':
                print("프로그램을 종료합니다.")
                break
            
            else:
                print("잘못된 선택입니다. 1-5 사이의 숫자를 입력하세요.")
                
        except KeyboardInterrupt:
            print("\n\n사용자에 의해 중단되었습니다.")
            break
        except Exception as e:
            print(f"오류 발생: {e}")
            continue


if __name__ == "__main__":
    main()