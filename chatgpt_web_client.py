import json
import uuid
import re
import hashlib
import base64
import time

# Cloudflare TLS Fingerprint bypass: Use curl_cffi if installed
try:
    from curl_cffi import requests
    USE_CURL_CFFI = True
except ImportError:
    import requests
    USE_CURL_CFFI = False

class ChatGPTWebClient:
    """
    ChatGPT 웹 백엔드 API 리버스 엔지니어링 클라이언트.
    - curl_cffi를 통한 Cloudflare TLS 우회
    - Sentinel Chat Requirements 토큰 획득
    - Proof of Work(PoW) 자동 계산
    - Custom GPT(Gizmo) 대화방 지원
    """
    def __init__(self, session_token: str, user_agent: str):
        self.session_token = session_token
        self.user_agent = user_agent
        self.base_url = "https://chatgpt.com"
        self.access_token = None
        self.device_id = str(uuid.uuid4())

        self.headers = {
            "User-Agent": user_agent,
            "Accept": "text/event-stream",
            "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
            "Oai-Device-Id": self.device_id,
            "Oai-Language": "ko-KR",
            "Origin": "https://chatgpt.com",
            "Referer": "https://chatgpt.com/",
            "Sec-Ch-Ua": '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            "Sec-Ch-Ua-Mobile": "?0",
            "Sec-Ch-Ua-Platform": '"macOS"',
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin"
        }

        # Maps conversation_id → parent_message_id
        self.conversation_pointers = {}
        # Maps conversation_id → gizmo_id
        self.conversation_gizmos = {}
        # Maps conversation_id → model slug
        self.conversation_models = {}
        # Maps conversation_id → bool (supports thinking/reasoning)
        self.conversation_thinking = {}

        if not USE_CURL_CFFI:
            print("[경고] 'curl_cffi'가 설치되지 않았습니다. 표준 'requests'로 폴백합니다.")
            print("[경고] Cloudflare 403 오류가 발생할 수 있습니다.")
        else:
            print("[System] curl_cffi 로드 완료. Chrome TLS 핑거프린트 모방으로 Cloudflare 우회 중.")

        self.refresh_access_token()

    # ─────────────────────────────────────────────
    # 내부 HTTP 래퍼
    # ─────────────────────────────────────────────

    def _make_request(self, method: str, url: str, **kwargs) -> requests.Response:
        """
        curl_cffi (Chrome 모방) 또는 표준 requests를 통해 HTTP 요청.
        모든 요청에 세션 쿠키를 자동 주입.
        """
        if "cookies" not in kwargs:
            kwargs["cookies"] = {}
        kwargs["cookies"]["__Secure-next-auth.session-token"] = self.session_token

        print(f"[DEBUG] {method} {url}")
        if USE_CURL_CFFI:
            # Enforce HTTP/1.1 to prevent HTTP/2 stream closed cleanly error (curl 92)
            resp = requests.request(method, url, impersonate="chrome", http_version=1, **kwargs)
        else:
            resp = requests.request(method, url, **kwargs)

        if resp.status_code not in (200, 201):
            print(f"[DEBUG] ← 상태코드: {resp.status_code}")
            try:
                body = resp.content  # raw bytes
                # brotli 수동 디코딩 시도
                try:
                    import brotli
                    decoded = brotli.decompress(body).decode("utf-8", errors="replace")
                except Exception:
                    decoded = body.decode("utf-8", errors="replace")
                print(f"[DEBUG] ← 응답 본문: {decoded[:2000]}")
            except Exception as e:
                print(f"[DEBUG] ← 응답 본문 파싱 실패: {e}")
        else:
            print(f"[DEBUG] ← 상태코드: {resp.status_code} OK")

        return resp

    # ─────────────────────────────────────────────
    # 인증 및 토큰 갱신
    # ─────────────────────────────────────────────

    def refresh_access_token(self):
        """세션 쿠키로 JWT accessToken을 획득합니다."""
        url = f"{self.base_url}/api/auth/session"
        headers = self.headers.copy()
        headers["Accept"] = "application/json"

        resp = self._make_request("GET", url, headers=headers, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            token = data.get("accessToken")
            if token:
                self.access_token = token
                self.headers["Authorization"] = f"Bearer {token}"
                print("[System] accessToken 획득 성공.")
            else:
                raise PermissionError(f"accessToken 없음. 세션 데이터: {data}")
        elif resp.status_code == 403:
            raise PermissionError("403: Cloudflare 차단 또는 IP 플래그됨.")
        elif resp.status_code == 401:
            raise PermissionError("401: 세션 토큰 만료 또는 무효.")
        else:
            resp.raise_for_status()

    # ─────────────────────────────────────────────
    # Sentinel Chat Requirements + PoW
    # ─────────────────────────────────────────────

    def _solve_proof_of_work(self, seed: str, difficulty: str) -> str:
        """
        OpenAI PoW 챌린지 해결.
        - JS의 generateProofToken과 동일한 알고리즘 사용.
        - config 배열에 각종 브라우저/하드웨어 속성과 user_agent를 바인딩하여 sha3_512 해시 생성.
        """
        import random

        print(f"[System] PoW 계산 시작... (seed={seed[:16]}..., difficulty={difficulty})")
        start = time.time()

        cores = [1, 2, 4]
        screens = [3008, 4010, 6000]
        reacts = [
            '_reactListeningcfilawjnerp',
            '_reactListening9ne2dfo1i47',
            '_reactListening410nzwhan2a',
        ]
        acts = ['alert', 'ontransitionend', 'onprogress']

        core = random.choice(cores)
        screen = random.choice(screens) + core
        react = random.choice(cores)
        act = random.choice(screens)

        # JS: new Date().toString()
        parse_time = time.strftime('%a %b %d %Y %H:%M:%S GMT%z (%Z)')

        # plugins- 의 대시가 U+2212 Minus Sign 인 것 주의!
        config = [
            screen,
            parse_time,
            4294705152,
            0,
            self.user_agent,
            'https://tcr9i.chat.openai.com/v2/35536E1E-65B4-4D96-9D97-6ADB7EFF8147/api.js',
            'dpl=1440a687921de39ff5ee56b92807faaadce73f13',
            'en',
            'en-US',
            4294705152,
            'plugins−[object PluginArray]',
            react,
            act,
        ]

        diff_len = len(difficulty)

        for i in range(200000):
            config[3] = i
            # JS JSON.stringify()와 완벽한 형식을 맞추기 위해 separators=(',', ':') 사용
            json_data = json.dumps(config, separators=(',', ':'), ensure_ascii=False)
            base = base64.b64encode(json_data.encode('utf-8')).decode('utf-8')
            
            hasher = hashlib.sha3_512()
            hasher.update((seed + base).encode('utf-8'))
            hash_hex = hasher.hexdigest()

            if hash_hex[:diff_len] <= difficulty:
                elapsed = time.time() - start
                print(f"[System] PoW 해결 완료! nonce={i}, 소요시간={elapsed:.2f}초")
                return 'gAAAAAB' + base

        elapsed = time.time() - start
        print(f"[경고] PoW 해결 실패 (20만 회 초과). 폴백을 사용합니다. 소요시간={elapsed:.2f}초")
        fallback_base = base64.b64encode(f'"{seed}"'.encode('utf-8')).decode('utf-8')
        return 'gAAAAABwQ8Lk5FbGpA2NcR9dShT6gYjU7VxZ4D' + fallback_base

    def fetch_sentinel_token(self, conversation_id: str) -> dict:
        """
        /sentinel/chat-requirements 엔드포인트를 호출하여
        Sentinel 토큰과 PoW 챌린지를 가져옵니다.
        반환: {"sentinel_token": str, "pow_result": str or None}
        """
        url = f"{self.base_url}/backend-api/sentinel/chat-requirements"
        headers = self.headers.copy()
        headers["Content-Type"] = "application/json"
        headers["Accept"] = "application/json"

        body = {"conversation_id": conversation_id}

        resp = self._make_request("POST", url, headers=headers, json=body, timeout=15)

        result = {"sentinel_token": None, "pow_result": None, "pow_difficulty": None}

        if resp.status_code == 200:
            try:
                data = resp.json()
                print(f"[DEBUG] Sentinel 응답: {json.dumps(data, ensure_ascii=False)[:500]}")
                result["sentinel_token"] = data.get("token")

                pow_data = data.get("proofofwork", {})
                if pow_data.get("required"):
                    seed = pow_data.get("seed", "")
                    difficulty = pow_data.get("difficulty", "")
                    if seed and difficulty:
                        result["pow_result"] = self._solve_proof_of_work(seed, difficulty)
                        result["pow_difficulty"] = difficulty  # difficulty도 같이 저장
            except Exception as e:
                print(f"[경고] Sentinel 응답 파싱 실패: {e}")
        else:
            print(f"[경고] Sentinel 엔드포인트 {resp.status_code} 응답. 헤더 없이 진행합니다.")

        return result

    # ─────────────────────────────────────────────
    # URL 파싱
    # ─────────────────────────────────────────────

    def parse_conversation_input(self, conv_input: str) -> str:
        """URL 또는 UUID에서 conversation_id 및 gizmo_id를 추출합니다."""
        conv_input = conv_input.strip()
        conversation_id = conv_input
        gizmo_id = None

        if conv_input.startswith("http"):
            gizmo_match = re.search(r"/g/([^/]+)/c/([^/?\s]+)", conv_input)
            if gizmo_match:
                gizmo_id = gizmo_match.group(1)
                conversation_id = gizmo_match.group(2)
            else:
                normal_match = re.search(r"/c/([^/?\s]+)", conv_input)
                if normal_match:
                    conversation_id = normal_match.group(1)
        elif "/" in conv_input:
            parts = conv_input.split("/")
            if len(parts) >= 3 and parts[-2] == "c":
                gizmo_id = parts[-3]
                conversation_id = parts[-1]

        if gizmo_id:
            self.conversation_gizmos[conversation_id] = gizmo_id
            print(f"[System] Custom GPT 감지! Gizmo ID: {gizmo_id}, Conversation: {conversation_id}")

        return conversation_id

    # ─────────────────────────────────────────────
    # 대화방 초기화
    # ─────────────────────────────────────────────

    def fetch_parent_message_id(self, conversation_id: str) -> str:
        """대화방의 최신 메시지 ID를 가져옵니다."""
        url = f"{self.base_url}/backend-api/conversation/{conversation_id}"
        headers = self.headers.copy()
        headers["Accept"] = "application/json"

        gizmo_id = self.conversation_gizmos.get(conversation_id)
        if gizmo_id:
            headers["Referer"] = f"{self.base_url}/g/{gizmo_id}/c/{conversation_id}"
        else:
            headers["Referer"] = f"{self.base_url}/c/{conversation_id}"

        resp = self._make_request("GET", url, headers=headers, timeout=15)

        if resp.status_code == 401:
            self.refresh_access_token()
            headers["Authorization"] = f"Bearer {self.access_token}"
            resp = self._make_request("GET", url, headers=headers, timeout=15)

        if resp.status_code == 200:
            data = resp.json()
            print(f"[DEBUG] GET 응답 키 목록: {list(data.keys())}")

            # 모델 감지: default_model_slug 또는 model 키 사용
            detected_model = data.get("default_model_slug") or data.get("model")
            if detected_model and conversation_id not in self.conversation_models:
                self.conversation_models[conversation_id] = detected_model
                # thinking 모델 여부 판단
                THINKING_MODELS = [
                    "o1", "o1-mini", "o1-preview", "o3", "o3-mini", "o4-mini",
                    "thinking", "reasoning"
                ]
                is_thinking = any(t in detected_model.lower() for t in THINKING_MODELS)
                self.conversation_thinking[conversation_id] = is_thinking
                status = "🧠 thinking 모드 지원" if is_thinking else "💬 일반 모드"
                print(f"[System] 대화방 모델 자동 감지: '{detected_model}' ({status})")

            current_node = data.get("current_node")
            if current_node:
                return current_node

        print(f"[경고] current_node 획득 실패. 새 UUID를 부모 ID로 사용합니다.")
        return str(uuid.uuid4())

    # ─────────────────────────────────────────────
    # 메시지 전송
    # ─────────────────────────────────────────────

    def send_message(self, conversation_input: str, message_text: str) -> str:
        """
        대화방에 메시지를 전송하고 최종 응답 텍스트를 반환합니다.
        Sentinel 토큰과 PoW를 자동으로 계산하여 포함합니다.
        """
        conversation_id = self.parse_conversation_input(conversation_input)

        if conversation_id not in self.conversation_pointers:
            self.conversation_pointers[conversation_id] = self.fetch_parent_message_id(conversation_id)

        parent_id = self.conversation_pointers[conversation_id]
        message_id = str(uuid.uuid4())

        gizmo_id = self.conversation_gizmos.get(conversation_id)
        model_name = self.conversation_models.get(conversation_id, "gpt-4o")
        print(f"[System] 사용 모델: '{model_name}'")

        # Sentinel 토큰 + PoW 계산
        sentinel_data = self.fetch_sentinel_token(conversation_id)
        sentinel_token = sentinel_data.get("sentinel_token")
        pow_result = sentinel_data.get("pow_result")

        payload = {
            "action": "next",
            "messages": [
                {
                    "id": message_id,
                    "author": {"role": "user"},
                    "content": {
                        "content_type": "text",
                        "parts": [message_text]
                    },
                    "metadata": {}
                }
            ],
            "conversation_id": conversation_id,
            "parent_message_id": parent_id,
            "model": model_name,
            "timezone_offset_min": -240,
            "history_and_training_disabled": False,
            "websocket_request_id": str(uuid.uuid4()),
            "conversation_mode": {"kind": "primary_assistant"},
            # 최신 ChatGPT 웹 클라이언트 필수 필드들
            "suggestions": [],
            "force_paragen": False,
            "force_paragen_model_slug": "",
            "force_nulligen": False,
            "force_rate_limit": False,
            "reset_rate_limits": False,
            "client_contextual_info": {
                "is_dark_mode": True,
                "time_since_loaded": 42,
                "page_height": 1024,
                "page_width": 1440,
                "pixel_ratio": 2,
                "screen_height": 1024,
                "screen_width": 1440
            }
        }

        # Thinking/Reasoning 모델일 경우 reasoning_effort 추가
        is_thinking_model = self.conversation_thinking.get(conversation_id, False)
        if is_thinking_model and not gizmo_id:
            payload["reasoning_effort"] = "medium"
            print("[System] 🧠 reasoning_effort='medium' 주입 완료 (thinking 모드 강제 활성화)")

        # Custom GPT 모드 설정
        if gizmo_id:
            payload["conversation_mode"] = {
                "kind": "gizmo_interaction",
                "gizmo_id": gizmo_id
            }

        url = f"{self.base_url}/backend-api/conversation"
        headers = self.headers.copy()
        headers["Content-Type"] = "application/json"

        if gizmo_id:
            headers["Referer"] = f"{self.base_url}/g/{gizmo_id}/c/{conversation_id}"
        else:
            headers["Referer"] = f"{self.base_url}/c/{conversation_id}"

        # Sentinel 토큰 헤더 삽입
        if sentinel_token:
            headers["Openai-Sentinel-Chat-Requirements-Token"] = sentinel_token
            print(f"[System] Sentinel 토큰 헤더 삽입 완료.")

        if pow_result:
            headers["Openai-Sentinel-Proof-Token"] = pow_result
            print(f"[System] Sentinel Proof 토큰 헤더 삽입 완료.")

        try:
            resp = self._make_request("POST", url, headers=headers, json=payload, stream=True, timeout=60)

            if resp.status_code == 401:
                print("[System] 토큰 만료. 갱신 후 재시도합니다...")
                self.refresh_access_token()
                headers["Authorization"] = f"Bearer {self.access_token}"
                resp = self._make_request("POST", url, headers=headers, json=payload, stream=True, timeout=60)

            if resp.status_code != 200:
                resp.raise_for_status()

            final_text = ""
            last_message_id = None
            
            # 실시간 스트리밍 출력을 위한 상태 변수
            printed_thinking_len = 0
            printed_text_len = 0
            has_started_thinking = False
            has_started_text = False
            has_logged_model = False

            for line in resp.iter_lines():
                if not line:
                    continue
                decoded = line.decode("utf-8").strip()
                if decoded.startswith("data:"):
                    data_str = decoded[5:].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        data_json = json.loads(data_str)

                        # 대화방 ID 변경 감지 (서버 포크)
                        returned_conv_id = data_json.get("conversation_id")
                        if returned_conv_id and returned_conv_id != conversation_id:
                            print(f"\n[System] 대화방 ID 변경 감지 (서버 포크): {conversation_id} -> {returned_conv_id}")
                            # Mappings 업데이트
                            if conversation_id in self.conversation_pointers:
                                self.conversation_pointers[returned_conv_id] = self.conversation_pointers.pop(conversation_id)
                            if conversation_id in self.conversation_gizmos:
                                self.conversation_gizmos[returned_conv_id] = self.conversation_gizmos.pop(conversation_id)
                            if conversation_id in self.conversation_models:
                                self.conversation_models[returned_conv_id] = self.conversation_models.pop(conversation_id)
                            
                            gizmo_id = self.conversation_gizmos.get(returned_conv_id)
                            if gizmo_id:
                                new_url = f"{self.base_url}/g/{gizmo_id}/c/{returned_conv_id}"
                            else:
                                new_url = f"{self.base_url}/c/{returned_conv_id}"
                            print(f"[System] 새 대화방 주소: {new_url}")
                            conversation_id = returned_conv_id

                        msg = data_json.get("message")
                        if msg:
                            last_message_id = msg.get("id")
                            
                            returned_model = msg.get("metadata", {}).get("model_slug")
                            if returned_model and not has_logged_model:
                                print(f"\n[System] 서버 실제 응답 모델명: '{returned_model}'")
                                has_logged_model = True
                                
                            content = msg.get("content")
                            if content:
                                ctype = content.get("content_type")
                                parts = content.get("parts", [])
                                
                                # thinking 청크는 parts[0]이 dict일 수 있음
                                if parts:
                                    part0 = parts[0]
                                    # thinking 타입: part가 dict {"type":"thinking", "thinking": "..."} 형태
                                    if isinstance(part0, dict) and part0.get("type") == "thinking":
                                        thinking_text = part0.get("thinking", "")
                                        if thinking_text:
                                            if not has_started_thinking:
                                                print("\n🧠 [사고 과정 시작] ", end="", flush=True)
                                                has_started_thinking = True
                                            delta = thinking_text[printed_thinking_len:]
                                            print(delta, end="", flush=True)
                                            printed_thinking_len = len(thinking_text)
                                    elif isinstance(part0, str) and part0:
                                        current_accumulated = part0
                                        
                                        if ctype == "thinking":
                                            if not has_started_thinking:
                                                print("\n🧠 [사고 과정 시작] ", end="", flush=True)
                                                has_started_thinking = True
                                            delta = current_accumulated[printed_thinking_len:]
                                            print(delta, end="", flush=True)
                                            printed_thinking_len = len(current_accumulated)
                                            
                                        elif ctype == "text":
                                            if has_started_thinking and not has_started_text:
                                                print("\n\n💡 [답변 생성 시작] ", end="", flush=True)
                                                has_started_text = True
                                            elif not has_started_text:
                                                has_started_text = True
                                                
                                            delta = current_accumulated[printed_text_len:]
                                            print(delta, end="", flush=True)
                                            printed_text_len = len(current_accumulated)
                                            final_text = current_accumulated
                    except json.JSONDecodeError:
                        continue

            print() # 개행 추가

            if not final_text:
                raise ValueError("응답 스트림이 비어 있습니다.")

            self.conversation_pointers[conversation_id] = last_message_id or message_id
            return final_text

        except Exception as e:
            raise ConnectionError(f"HTTP payload request to ChatGPT failed: {e}")
