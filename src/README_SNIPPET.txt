
How to test the API (quick guide)

1) Prepare environment (PowerShell)

Set your Gemini API key and (optionally) model and port. Replace <YOUR_KEY> with your key:

```powershell
$env:GEMINI_API_KEY = '<YOUR_KEY>'
# optional overrides
$env:GEMINI_MODEL = '...'
$env:PORT = '8080'
```

2) Activate the project's virtual environment and run the Flask app (example)

```powershell
& .\.venv\Scripts\Activate.ps1
python src\chatbot_api.py
```

3) Send a test request (PowerShell Invoke-RestMethod)

```powershell
$body = @{ message = "I keep feeling anxious and can't sleep. What should I do?"; session_id = "test-session-1" } | ConvertTo-Json
Invoke-RestMethod -Uri 'http://localhost:8080/chat' -Method Post -ContentType 'application/json' -Body $body
```

Or use curl (cross-platform):

```bash
curl -X POST http://localhost:8080/chat -H "Content-Type: application/json" -d '{"message":"I keep feeling anxious and can't sleep. What should I do?","session_id":"test-session-1"}'
```

4) Expected response (JSON)

The API returns a JSON object containing at least:
- `reply`: the assistant's text reply
- `session_id`: echoed session id
- `tags`: an array of psychological tags detected (e.g. ["anxiety", "sleep"] or ["normal"]) 

Example response snippet:

```json
{
  "reply": "Mình hiểu rằng bạn đang lo lắng và mất ngủ...",
  "session_id": "test-session-1",
  "tags": ["anxiety"]
}
```

Notes:
- If you see `analysis_failed` or `error_parsing` in `tags`, the analysis call to the upstream model failed or returned unexpected data.
- Ensure `GEMINI_API_KEY` is valid and your machine has network access to the Gemini API base URL configured in `.env` or environment.


5) Postman quick-start

 - Create a new POST request in Postman to:
   `http://localhost:8080/chat`
 - In the "Headers" tab add: `Content-Type: application/json`
 - In the "Body" tab choose "raw" and paste a JSON body, for example:

```json
{
  "message": "I keep feeling anxious and can't sleep. What should I do?",
  "session_id": "postman-session-1"
}
```

Postman environment variables (optional):
 - Add `GEMINI_API_KEY` to an environment and set it to your key, or export it on your machine before running the server.

Tests script (Postman Tests tab) — asserts basic response shape:

```javascript
pm.test("status is 200", function () {
    pm.response.to.have.status(200);
});

pm.test("response has required fields", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData).to.have.property('reply');
    pm.expect(jsonData).to.have.property('session_id');
    pm.expect(jsonData).to.have.property('tags');
    pm.expect(Array.isArray(jsonData.tags)).to.be.true;
});
```

Notes for Postman:
 - Start the Flask app locally before sending the request.
 - If Postman cannot reach the server, ensure firewall or Windows Defender isn't blocking Python.

