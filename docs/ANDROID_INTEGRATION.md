# Android integration (API contract)

Backend: `uvicorn app.api:app --host 0.0.0.0 --port 8000`

## POST /chat
Request (JSON): `{"message": "How do I use a fire extinguisher?", "category": "fire"}`
`category` is optional: `fire`, `earthquake`, `road`, `home`. `message` is 1 to 500 characters.
If `APP_API_KEY` is set on the server, send header `X-API-Key`.

Response (JSON):
```json
{
  "status": "ok",                       // ok | unsure | error
  "answer": "Remember PASS ... [1]",
  "sources": [{"title": "...", "source": "Rescue 1122", "url": "...", "category": "fire", "score": 0.61, "snippet": "..."}],
  "emergency": false,
  "emergency_notice": null,             // text to show in a red banner when emergency is true
  "disclaimer": "SafetyWise gives learning guidance ...",
  "latency_sec": 3.4
}
```
Errors: 401 wrong key, 422 empty message / bad category.
`unsure` = nothing relevant was found (show the answer text, it already says so). `error` = the LLM service failed.

## Android side (app currently has an `AssistantFragment` placeholder)
1. `AndroidManifest.xml`: add `<uses-permission android:name="android.permission.INTERNET" />`
2. `app/build.gradle.kts`: add `implementation("com.squareup.okhttp3:okhttp:4.12.0")` (check the latest version).
3. Create `ChatRepository.kt` that POSTs the JSON above and parses the response (org.json is already used in the project).
4. Replace the placeholder with a chat screen: input box, message list, a "Sources" section under each answer,
   the red emergency banner, the disclaimer text, a loading indicator, and a friendly message on timeout / no internet.
5. Emulator reaches your laptop at `http://10.0.2.2:8000`. For a real device use the deployed HTTPS URL.
6. The LLM key lives ONLY on the server `.env`. Never put it in the app.

## POST /quiz  (AI-generated quiz, same format as the app's quiz JSON)
Request: `{"topic": "kitchen oil fire", "category": "fire", "n": 5}`  (n = 1 to 10)
Response: `{"status": "ok", "questions": [{"id": "fire_gq1", "question": "...", "options": ["..","..","..",".."], "answerIndex": 2, "explanation": "...", "source": {"title": "...", "source": "..."}, "reviewed": false}], "disclaimer": "...", "latency_sec": 4.1}`
`status` can be `ok`, `unsure` (no usable sources) or `error`. Questions are drafts; review before publishing.

## POST /explain  (why a scenario choice is safe or unsafe)
Request: `{"situation": "A pan of cooking oil catches fire", "chosen_option": "Pour water on the pan", "category": "fire"}`
Response: `{"status": "ok", "answer": "Unsafe. ... [1]", "sources": [...], "disclaimer": "...", "latency_sec": 2.8}`
