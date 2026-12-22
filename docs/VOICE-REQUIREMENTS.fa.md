Resume Iranian Emerald development immediately. My usage limit has been reset.

Read the original master prompt, `docs/REQUIREMENTS.fa.md`, `docs/TODO.fa.md`, `docs/HANDOFF.md`, current Git status, and all existing changes. Continue from the latest checkpoint without restarting or duplicating completed work.

## 1. CRITICAL PRIORITY — Fix real-time voice communication

Although previous automated tests reported successful LiveKit audio transmission, I cannot actually have a voice conversation with the other participant inside the negotiation room.

I want a fully functional, real-time, two-way voice conversation between the buyer and seller, similar to a private Clubhouse room.

Investigate the actual root cause and fix it completely.

Check and verify:

- LiveKit server configuration and connectivity.
- WebRTC signaling and audio transmission.
- WebSocket connections.
- STUN/TURN, ICE, NAT, firewall, and required ports.
- HTTPS and browser secure-context requirements.
- Microphone permissions and device selection.
- Audio publishing, subscription, playback, and autoplay restrictions.
- Correct room membership and access tokens.
- Buyer and seller joining the same private voice room.
- Desktop and mobile browser compatibility.
- LAN access, including the current mobile testing environment.
- Reconnection after temporary internet interruption.
- Clear and actionable connection error messages.

The voice interface must provide:

- Join and leave voice conversation.
- Microphone on/off.
- Participant presence and connection status.
- Speaking indicators.
- Microphone selection and permission guidance.
- Real-time simultaneous two-way conversation.
- Professional, intuitive, responsive UI in all four languages and both themes.

Do not confuse live voice conversations with recorded voice messages or AI transcription. All three are separate capabilities.

Do not consider this issue resolved merely because synthetic audio packets are transmitted in automated tests. Verify actual audio publishing, reception, and playback between two independent authenticated browser sessions.

Prepare a working environment where I can personally test voice communication between buyer and seller using my computer and phone. Provide the correct URLs and short testing instructions.

If real microphone testing or international connectivity requires my participation, clearly explain that limitation. Do not fabricate successful results.

## 2. Complete the negotiation room and AI

Verify and complete all original requirements:

- Real-time text messaging.
- Voice messages and attachments.
- Live two-way voice conversations.
- Self-hosted AI without paid API dependencies.
- Audio transcription and automatic language detection.
- Multilingual translation and summaries.
- Structured extraction of commercial terms.
- Editable AI-generated agreements and contract drafts.
- Unlimited proposals and counterproposals.
- Version history and bilateral approval.
- Recording consent, privacy, and access controls.

Preserve the original conversation and all document versions. AI must never automatically approve a commercial agreement on behalf of either party.

## 3. Resume all remaining project requirements

The previous execution stopped around payment QR codes, multilingual Incoterms guidance, and PostgreSQL concurrency testing.

Verify the latest changes and continue completing all unfinished requirements across the original 20 modules and 140 acceptance criteria, including:

- All five sales workflows.
- Product page redesign and premium UI/UX.
- Product images and videos.
- Packaging and real market pricing.
- Domestic and international payments.
- Professional invoices, proforma invoices, contracts, and PDF documents.
- All 11 Incoterms rules.
- Shipping, export, tracking, and legal policies.
- Customer and admin dashboards.
- Four languages: Persian, English, Turkish, and Arabic.
- Dark/Light themes and responsive design.
- Security, performance, regression testing, and production readiness.

Preserve the existing real Gmail email delivery and authentication configuration. Do not replace actual email delivery with a local test mailbox in the environment I use.

Protect existing databases, Docker volumes, customer data, and working functionality.

## 4. Progress tracking

Update the existing 140-item checklist using actual implementation and test evidence.

Show me a concise report in Persian containing:

- Actual verified completion percentage.
- Completed and remaining requirements.
- Remaining tasks grouped by module.
- Current task and next task.
- Latest test results.
- Remaining bugs and external blockers.

Keep `docs/TODO.fa.md` and `docs/HANDOFF.md` updated after each milestone.

## 5. Execution speed and final delivery

Work as quickly and efficiently as possible without sacrificing quality.

Parallelize independent tasks where safe. Avoid unnecessary research, repetitive analysis, redundant work, overengineering, and lengthy progress reports.

Do not stop after fixing voice communication. Immediately continue all remaining tasks without waiting for approval.

If a genuine external blocker exists, document it and continue with other achievable requirements.

Do not fabricate production data, prices, test results, or completion percentages.

Do not merely provide plans or explanations. Implement, integrate, test, fix, and complete the entire project.

Start by fixing the actual voice communication problem now, then continue until all technically achievable requirements are completed and verified.