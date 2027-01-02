# Privacy Policy

**Effective date:** January 2, 2027  
**App:** SoloLexis (iOS, iPadOS, macOS, Windows, Linux)  
**Developer:** Cheng Jiang (sky-jiangcheng)

SoloLexis is a local-first language-expression app. We do not operate a cloud service, we do not require an account, and we do not collect your practice data. This policy explains what stays on your device and what, if anything, leaves it.

## 1. Data stored on your device

All of the following are stored locally on your device (a SQLite session store, a local configuration file, and browser-style local storage):

- **Practice content** — your written sentences, turns, scores, session history, mistakes, learning records, and optional personal notes or memory entries.
- **Settings** — target language, interface language, rubric dimensions and weights, partner and scenario preferences, theme, and display name.
- **Local usage counters** — first-sentence timing, feedback shown, and practice dates, used only to display your own progress indicators. These counters never leave your device; there is no analytics, telemetry upload, crash reporting, or advertising SDK.

You can export your sessions and learning records to Markdown or JSON, delete individual sessions, or clean up old sessions from within the app. Uninstalling the app removes this local data.

## 2. API keys and model connections

SoloLexis does not include a shared backend or any developer-operated API key. To generate scores, replies, or speech, **you** choose a model provider:

- **On iOS, first-time setup defaults to Qwen (DashScope / Alibaba Cloud Model Studio)**, a filed generative-AI service in mainland China. This is only a preset: SoloLexis does not embed an API key, and you must enter your own DashScope API key in Settings before practicing. Requests go directly from your device to Alibaba Cloud using your key, and token charges are billed to your own Alibaba Cloud account. In mainland-China App Store installs, the app detects the storefront at runtime and enables only this filed provider so that the app's declared AI service matches actual usage; other storefronts keep full provider choice.
- **Local models** (for example, Ollama running on your own machine): your text stays on your device and local network.
- **Hosted models** (any OpenAI-compatible endpoint you configure, such as DeepSeek, Alibaba Cloud Model Studio, or your own server): the sentences and prompts needed for that request are sent **directly from your device to the endpoint you selected**, using the API key you provide. Your API key is encrypted at rest on your device and is never sent to the developer.

We do not receive, log, or have access to requests made to your chosen provider. Those requests are governed by that provider's own privacy policy and terms.

If you use voice input, SoloLexis requests microphone permission only when you start a voice practice. Depending on your chosen speech engine, audio is either recognized inside the WebView or recorded and sent directly to the speech-to-text endpoint you configured — never to the developer.

## 3. Optional read-only LAN sync

The app includes an optional, manual read-only LAN server for copying a configuration snapshot to another device on your private network. It is **off by default**. When you turn it on, access requires both a private-network address and a 6-digit pairing code shown in the app, and the response is a read-only snapshot with all secrets stripped. There are no write endpoints. Stop it in Settings at any time.

## 4. Information we do not collect

- No account, email address, phone number, or identity information
- No advertising identifiers, tracking pixels, or third-party analytics
- No crash logs or diagnostic reports sent to the developer
- No copies of your practice history, API keys, or audio recordings on developer-controlled servers

## 5. Children's privacy

The app is not directed to children under 13 and does not knowingly collect personal information from them.

## 6. Changes to this policy

If this policy changes, the updated version will be published at this URL with a new effective date. Continued use of the app after a change means you accept the updated policy.

## 7. Contact

Questions or privacy concerns: [GitHub Issues](https://github.com/sky-jiangcheng/sololexis/issues).
