# ChatGPT Web Session Multi-Agent Reasoning Harness

This repository contains a lightweight, reverse-engineered implementation of a multi-agent reasoning harness utilizing a **ChatGPT Plus web session**. It routes feedback loops between two distinct conversation threads (acting as separate personas) without relying on official API usage tokens or billing, leveraging human behavior simulation to avoid rate limiting and bot detection.

---

## 1. System Architecture

The orchestrator operates locally and coordinates the messaging cycle through ChatGPT's internal backend endpoints:

```
                  ┌──────────────────────────────┐
                  │                              │
                  │     Local Orchestrator       │
                  │          (main.py)           │
                  │                              │
                  └──────┬────────────────┬──────┘
                         │                ▲
      1. Prompt with     │                │  4. Returns refined
         critic feedback │                │     math proofs
                         ▼                │
             ┌──────────────────┐  ┌──────┴───────────┐
             │                  │  │                  │
             │    Session A:    │  │    Session B:    │
             │   @Math_Genius   │  │  @Brutal_Mentor  │
             │ (ID: Solver)     │  │ (ID: Validator)  │
             │                  │  │                  │
             └──────────┬───────┘  └──────▲───────────┘
                        │                 │
                        │ 2. Proposes     │ 3. Reviews output;
                        │    geometric    │    looks for "VERIFIED"
                        │    zeta proof   │    termination token
                        └─────────────────┘
```

### Flow Mechanics:
1. **Initial Input**: The orchestrator receives the target prompt and posts it to **Session A** (`CONVERSATION_ID_A`).
2. **Solver Response**: Session A generates its mathematical or logical formulation.
3. **Delay Buffer**: The orchestrator waits a randomized interval (5-10 seconds) to mimic human typing/reading speeds.
4. **Validation Feed**: The response from Session A is forwarded directly to **Session B** (`CONVERSATION_ID_B`).
5. **Review Assessment**: Session B analyzes the solution and generates critical feedback.
6. **Termination / Loop Refinement**:
   - If the keyword `VERIFIED` is found in Session B's critique, the script halts and outputs the final result.
   - Otherwise, the critique is formatted as input feedback and passed back to Session A to start the next iteration.

---

## 2. Open-Source Reference Integrations

This codebase replicates the reverse-engineering mechanisms from popular open-source ChatGPT clients:

1. **`acheong08 / ChatGPT` (Python)**:
   - Adopted the authentication exchange layer. We send the `__Secure-next-auth.session-token` cookie to `/api/auth/session` to acquire a temporary JWT `accessToken`, which is then used as the bearer credential.
   - Replicated conversation message tree preservation by tracking `parent_message_id` and updating pointers dynamically between iterations.
2. **`pterodactyl / chatgpt-io` (NodeJS)**:
   - Replicated custom browser request mimicking (specifically matching specific User-Agent signatures and request parameters like `timezone_offset_min`, `history_and_training_disabled: false`, and `action: 'next'`).
3. **OpenAI Auth Token Expiration Safety**:
   - Implemented passive token refresh routines that automatically catch a `401 Unauthorized` response mid-transaction, re-authenticating and retrying without terminating the run loop.

---

## 3. Setup Instructions

### Prerequisites
- Active **ChatGPT Plus** account.
- Python 3.10+ installed.

### Step 1: Install Dependencies
Install all required libraries via pip:
```bash
pip install -r requirements.txt
```

### Step 2: Extract Session Token & Conversation IDs

1. Open your web browser and log in to [chatgpt.com](https://chatgpt.com).
2. Open **Developer Tools** (`F12` or `Ctrl+Shift+I` / `Cmd+Opt+I`).
3. Navigate to **Application** -> **Storage** -> **Cookies** -> `https://chatgpt.com`.
4. Copy the value of the cookie named `__Secure-next-auth.session-token`.
5. Create **two separate chats** inside ChatGPT:
   - Chat 1: (Assign system instruction / prompt to behave as `@Math_Genius`). Copy the UUID from the end of the URL: `https://chatgpt.com/c/<CONVERSATION_ID_A>`
   - Chat 2: (Assign system instruction / prompt to behave as `@Brutal_Mentor`). Copy the UUID from the end of the URL: `https://chatgpt.com/c/<CONVERSATION_ID_B>`

### Step 3: Configure Environment

1. Clone or copy these scripts into your directory.
2. Duplicate `.env.template` and rename it to `.env`:
   ```bash
   cp .env.template .env
   ```
3. Open `.env` and fill in the copied properties:
   ```env
   CHATGPT_SESSION_TOKEN=eyJhbGciOiJkaXIiLCJlbmMiOiJBMjU2R0NNIi...
   USER_AGENT=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)...
   CONVERSATION_ID_A=3fa85f64-5717-4562-b3fc-2c963f66afa6
   CONVERSATION_ID_B=8f8d223c-bb4b-4aef-9005-067fbd962aa3
   ```

---

## 4. Run the Harness

Execute the orchestrator directly from the terminal:
```bash
python main.py
```

To run with a custom input query:
```bash
python main.py "Validate if P vs NP can be approached using geometric complexity theory."
```

---

## 5. Important Considerations & Anti-Ban Protections

1. **Anti-Ban Timing**: The orchestrator inserts a randomized 5-10 second sleep interval between requests. Do not reduce these delays significantly, as rapid requests without visual browsing signals will trigger rate limits.
2. **Parent Message Tracking**: The client tracks the UUID pointers for messages. If you send a message with an incorrect `parent_message_id`, OpenAI's backend will return a structure error or create a detached branch, breaking history tracking.
3. **Session Token Expiry**: The web token (`__Secure-next-auth.session-token`) usually expires after several days/weeks. When it does, the client will throw a `401 Unauthorized` exception. You must open your browser, copy the refreshed token value, and update `.env`.
4. **Cloudflare Blocking**: If Cloudflare triggers a JS challenge, pure HTTP requests will return a `403 Forbidden` status. If this occurs, it is recommended to proxy requests through an active browser session or use tools like `undetected-chromedriver` / Puppeteer to retrieve the active session cookie.
