import os
import time
import sys
import random
import itertools
from dotenv import load_dotenv
from chatgpt_web_client import ChatGPTWebClient

# .env 환경 변수 로드
load_dotenv()

SESSION_TOKEN = os.getenv("CHATGPT_SESSION_TOKEN")
USER_AGENT = os.getenv("USER_AGENT")
CONV_ID_A = os.getenv("CONVERSATION_ID_A")
CONV_ID_B = os.getenv("CONVERSATION_ID_B")

def validate_environment():
    """
    환경 변수가 올바르게 설정되었는지 확인합니다.
    """
    missing = []
    if not SESSION_TOKEN or "your_session_token" in SESSION_TOKEN:
        missing.append("CHATGPT_SESSION_TOKEN")
    if not USER_AGENT:
        missing.append("USER_AGENT")
    if not CONV_ID_A or "your_conversation_id" in CONV_ID_A:
        missing.append("CONVERSATION_ID_A")
    if not CONV_ID_B or "your_conversation_id" in CONV_ID_B:
        missing.append("CONVERSATION_ID_B")
    
    if missing:
        print("[오류] 설정값이 누락되었습니다! '.env' 파일을 확인해 주세요.")
        print(f"누락된 변수: {', '.join(missing)}")
        print("\n'.env.template' 파일을 '.env'로 복사한 뒤 실제 웹 세션 정보를 입력해야 합니다.")
        sys.exit(1)

def run_harness_system(initial_problem: str):
    validate_environment()
    
    print("=" * 60)
    print("🚀 ChatGPT 웹 세션 기반 멀티 에이전트 무한 토론 하네스 가동")
    print(f"방 A [Solver (해결사)]: {CONV_ID_A}")
    print(f"방 B [Checker (검증자)]: {CONV_ID_B}")
    print("=" * 60)
    print(f"\n최초 토론 주제:\n{initial_problem}\n")

    # 클라이언트 초기화
    try:
        client = ChatGPTWebClient(session_token=SESSION_TOKEN, user_agent=USER_AGENT)
    except Exception as e:
        print(f"[치명적 오류] 클라이언트 초기화 실패: {e}")
        sys.exit(1)

    current_input = initial_problem
    
    # 무한 루프 구현 (끝없이 이어지는 워크플로우)
    for round_num in itertools.count(1):
        print(f"\n⚡ --- [토론 라운드 {round_num}] --- ⚡")
        
        # ----------------------------------------------------
        # STEP 1: [Solver (해결사)] 제안 및 답변 생성
        # ----------------------------------------------------
        print("[시스템] 인간 행동 모방 중 (대기 및 입력 준비)...")
        delay_a = random.uniform(6.0, 12.0)
        time.sleep(delay_a)
        
        print(f"[시스템] [Solver (해결사)] 에이전트에게 전송 중... (지연 시간: {delay_a:.2f}초)")
        try:
            print("-" * 50)
            # chatgpt_web_client.py의 시그니처에 맞게 conversation_input 사용 및 실시간 스트리밍 출력
            response_A = client.send_message(conversation_input=CONV_ID_A, message_text=current_input)
            print("-" * 50)
        except PermissionError as perm_err:
            print(f"\n[인증 오류] 세션 쿠키가 만료되었거나 거부되었습니다: {perm_err}")
            print("웹 브라우저에서 쿠키를 새로 추출하여 .env 파일을 업데이트해 주세요.")
            break
        except Exception as e:
            print(f"\n[연결 오류] [Solver] 통신 중 문제가 발생했습니다: {e}")
            break
        
        # ----------------------------------------------------
        # STEP 2: [Checker (검증자)] 검증 및 반론 제안
        # ----------------------------------------------------
        print("[시스템] 인간 행동 모방 중 (대기 및 입력 준비)...")
        delay_b = random.uniform(6.0, 12.0)
        time.sleep(delay_b)
        
        print(f"[시스템] [Checker (검증자)] 에이전트에게 검증 요청 중... (지연 시간: {delay_b:.2f}초)")
        try:
            print("-" * 50)
            # Solver의 최종 출력을 그대로 Checker의 검증 인풋으로 전달하며 실시간 스트리밍 출력
            response_B = client.send_message(conversation_input=CONV_ID_B, message_text=response_A)
            print("-" * 50)
        except PermissionError as perm_err:
            print(f"\n[인증 오류] 세션 쿠키가 만료되었거나 거부되었습니다: {perm_err}")
            print("웹 브라우저에서 쿠키를 새로 추출하여 .env 파일을 업데이트해 주세요.")
            break
        except Exception as e:
            print(f"\n[연결 오류] [Checker] 통신 중 문제가 발생했습니다: {e}")
            break

        # ----------------------------------------------------
        # STEP 3: 탈출 조건 검사 (합의 및 검증 완료 여부)
        # ----------------------------------------------------
        if "VERIFIED" in response_B.upper() or "검증 완료" in response_B:
            print("\n🎉 [토론 종료] [Checker]가 최종 설계안에 대해 'VERIFIED' (검증 완료)를 선언했습니다!")
            print("성공적으로 완벽한 논리에 도달하여 토론 하네스를 종료합니다.")
            break
        
        # Checker의 피드백을 기반으로 Solver의 프롬프트를 구성하여 대화를 연속적으로 유기적 유지
        current_input = (
            f"검증자[Checker]가 당신의 이전 제안안에 대해 다음과 같은 취약점 및 개선점 피드백을 제시했습니다.\n"
            f"검증자의 반론에 대해 논리적으로 답변하고, 제안안을 한 단계 더 정밀하게 수정 및 보완해 주세요:\n\n"
            f"{response_B}"
        )
        
    print("\n🏁 에이전트 토론 프로세스가 완전히 종료되었습니다.")

if __name__ == "__main__":
    print("==========================================================")
    print("💬 ChatGPT 멀티 에이전트 무한 토론 하네스")
    print("==========================================================")
    
    # 커맨드라인 인자값으로 주제를 넘겨받았는지 확인
    if len(sys.argv) > 1:
        user_prompt = sys.argv[1].strip()
        print(f"[System] 커맨드라인 인자로부터 주제 감지: '{user_prompt}'")
    else:
        try:
            user_prompt = input("토론을 시작할 최초 주제나 지시사항을 입력하세요.\n(그냥 엔터(빈 값)를 누르거나 'proceed'를 입력하면 이어서 진행합니다): ").strip()
        except KeyboardInterrupt:
            print("\n프로그램을 종료합니다.")
            sys.exit(0)
        
    if not user_prompt:
        user_prompt = "proceed"
        
    run_harness_system(user_prompt)
