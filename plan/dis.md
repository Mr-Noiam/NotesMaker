read this image constain instruction of task
I can see your handwritten notes about a task. Here's what I can read:

**1) Fathom**
- google meet notes

**Task instructions:**
- Make a bot that will join meeting
- Bot will have a gmail account
- Use headless brows[er]
- ubuntu server
- docker container
- headless browser
- login → join meeting
- chrome custom profile
- bot account will
- login and then profile will be exported
- bot will join the link

This appears to be instructions for creating an automated bot that can join Google Meet meetings using a headless browser setup in Docker on Ubuntu, with a custom Chrome profile for authentication.

Is this a project you're working on? Would you like help with any specific part of implementing this bot?
yes bot will join meeting it purpose is to make notes like fanthom so that anyone who reads the docs will know the discussion that happened and we are to make it like not using any product like eleven labs just coded work and otherGot it! You want to build a meeting bot similar to Fathom that:
- Joins Google Meet meetings automatically
- Records/transcribes the meeting
- Generates comprehensive meeting notes
- All done with custom code (no third-party services like ElevenLabs)

Here's a technical architecture for this project:

## High-Level Architecture

**Components needed:**
1. **Meeting Bot** - Headless browser automation to join meetings
2. **Audio Capture** - Record meeting audio
3. **Speech-to-Text** - Transcribe audio to text
4. **Note Generation** - Process transcripts into structured notes
5. **Storage** - Save transcripts and notes

## Tech Stack Recommendation

**1. Meeting Automation:**
- Puppeteer/Playwright (headless Chrome)
- Docker container with Ubuntu
- Custom Chrome profile for persistence

**2. Audio Recording:**
- PulseAudio virtual audio device
- FFmpeg for audio capture
- Save as WAV/MP3 format

**3. Speech-to-Text (Free/Open Source):**
- **Whisper AI** (OpenAI's open-source model) - Best accuracy
- Run locally or on your server
- Multiple model sizes available

**4. Note Generation:**
- Local LLM (Llama, Mistral) or
- OpenAI API for summarization
- Custom prompts to structure notes

**5. Backend:**
- Python/Node.js
- FastAPI/Express for API
- PostgreSQL/MongoDB for storage

Would you like me to help you build this step by step? We can start with:
1. Setting up the headless browser to join meetings
2. Audio capture setup
3. Whisper integration for transcription
4. Note generation logic

Which part would you like to tackle first?
so in a ubuntu server the docker container will run that will run headless browser with bot profile with its gmail and it will get meeting link it will join it and then it will transcribe the speech and then that will be converted into notes
Exactly! You've got the flow right. Let me break down the complete architecture:

## System Flow

```
Ubuntu Server
  └── Docker Container
      └── Headless Chrome (Puppeteer/Playwright)
          └── Bot Gmail Profile (persistent)
              └── Join Google Meet via link
                  └── Capture Audio Stream
                      └── Real-time/Post Transcription (Whisper)
                          └── Generate Structured Notes (LLM)
                              └── Save to Database/Export
```

## Detailed Implementation Plan

### 1. **Docker Container Setup**
```dockerfile
FROM ubuntu:22.04

# Install dependencies
RUN apt-get update && apt-get install -y \
    chromium-browser \
    pulseaudio \
    ffmpeg \
    python3 \
    python3-pip \
    xvfb

# Install Puppeteer/Playwright
# Install Whisper
# Copy bot scripts
```

### 2. **Bot Profile Management**
- Create a dedicated Gmail account for the bot
- First-time login manually to save Chrome profile
- Export profile data to persist across container restarts
- Profile includes: cookies, session tokens, preferences

### 3. **Meeting Join Process**
```python
1. Receive meeting link (via API/webhook)
2. Launch headless Chrome with saved profile
3. Navigate to Google Meet link
4. Handle permissions (mic, camera)
5. Join meeting as bot
6. Start audio capture
```

### 4. **Audio Capture**
- Use PulseAudio to capture system audio
- FFmpeg to record audio stream
- Save chunks for processing (real-time) or full recording

### 5. **Transcription (Whisper)**
- Process audio chunks in real-time OR
- Process full recording after meeting ends
- Whisper runs locally in the container
- Output: Timestamped transcript

### 6. **Note Generation**
- Parse transcript with timestamps
- Use LLM (local Llama/Mistral or OpenAI API) to:
  - Summarize key points
  - Extract action items
  - Identify speakers (if possible)
  - Create structured notes

### 7. **Output Format**
```markdown
# Meeting Notes - [Date/Time]

## Attendees
- Bot joined as: [email]

## Summary
[High-level overview]

## Key Discussion Points
- Point 1
- Point 2

## Action Items
- [ ] Task 1 - Assigned to: Person
- [ ] Task 2

## Full Transcript
[Timestamped transcript]
```

## Key Challenges & Solutions

**Challenge 1: Google Meet may detect bot**
- Solution: Use real Chrome profile, realistic user-agent, human-like delays

**Challenge 2: Audio capture in headless mode**
- Solution: Xvfb (virtual display) + PulseAudio virtual sink

**Challenge 3: Resource intensive (Whisper + LLM)**
- Solution: Use smaller Whisper model (base/small), queue processing

**Challenge 4: Meeting permissions**
- Solution: Pre-configure Chrome profile with granted permissions

## Project Structure
```
meeting-bot/
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── bot/
│   ├── browser_automation.py
│   ├── audio_capture.py
│   ├── transcription.py
│   └── note_generator.py
├── profiles/
│   └── bot_chrome_profile/
├── storage/
│   ├── audio/
│   ├── transcripts/
│   └── notes/
└── api/
    └── server.py
```

**Want me to start building this? Which component should we tackle first:**
1. Docker setup with headless browser
2. Google Meet automation script
3. Audio capture mechanism
4. Whisper transcription setup
5. Full end-to-end MVP

What's your priority?
so can you do this and how much and the ubuntu server where will it run and there we will use docker container so its local or we use oracle cloud and whats the dificulty and also what about time i mean claude code will code and i will speckit with it so make project plan
# Meeting Bot Project - Complete Analysis & Plan

## 1. **Can I Do This?**

**YES!** This is absolutely doable. Here's what's involved:

### Technical Feasibility ✅
- **Browser Automation**: Standard (Puppeteer/Playwright) - You have experience with automation
- **Audio Capture**: Medium complexity - Docker + headless setup requires configuration
- **Whisper Transcription**: Easy - Well-documented, open-source
- **Note Generation**: Easy - You work with LLMs regularly
- **Docker Deployment**: Standard - You have DevOps knowledge

### Your Skillset Match ✅
- AI Engineer with LangGraph & multi-agent experience
- DevOps knowledge (Docker, deployment)
- Full-stack (React, Next.js, Node.js)
- Automation workflows (N8N)

**Verdict: This project fits your skillset perfectly!**

---

## 2. **Cost Estimation**

### Infrastructure Costs

**Option A: Oracle Cloud (RECOMMENDED)**
- **Free Tier** includes:
  - 2 AMD-based VMs (1/8 OCPU, 1GB RAM each)
  - OR 4 Arm-based VMs (1 OCPU, 6GB RAM each) ← **BEST CHOICE**
  - 200GB block storage
  - 10TB outbound data transfer/month
- **Cost: $0/month** (stays in free tier)
- **Specs sufficient for**: 1-2 concurrent meeting bots

**Option B: AWS/DigitalOcean**
- **t3.medium** (2 vCPU, 4GB RAM): ~$30-40/month
- Better performance for multiple concurrent meetings

**Option C: Local Development**
- Your own machine (testing)
- **Cost: $0**
- Not suitable for production

### Software/API Costs

| Component | Option | Cost |
|-----------|--------|------|
| **Transcription** | Whisper (local) | $0 |
| **Transcription** | Whisper API | ~$0.006/min |
| **Note Generation** | Local LLM (Llama) | $0 |
| **Note Generation** | OpenAI GPT-4 | ~$0.01-0.03 per meeting |
| **Storage** | Oracle Cloud Free | $0 |
| **Domain (optional)** | Namecheap | ~$10/year |

**Recommended Setup Cost: $0-5/month** (Oracle Free Tier + optional OpenAI for better notes)

---

## 3. **Where to Run? - Deployment Options**

### 🏆 **RECOMMENDED: Oracle Cloud Free Tier**

**Why Oracle?**
- Generous free tier (always free)
- ARM-based VMs with 6GB RAM
- Located in Pakistan-friendly regions
- No credit card tricks or sudden charges
- Perfect for your use case

**Setup:**
```
Oracle Cloud VM (Arm64)
├── Ubuntu 22.04 LTS
├── Docker + Docker Compose
├── Meeting Bot Container
└── Persistent storage volume
```

### Alternative: AWS EC2
- More expensive but more stable
- Better for production if scaling

### Development: Local
- Your laptop/desktop for testing
- Not for production use

---

## 4. **Difficulty Assessment**

### Overall Difficulty: **Medium** (6/10)

| Component | Difficulty | Time |
|-----------|-----------|------|
| Docker + Ubuntu Setup | Easy | 2-4 hours |
| Headless Browser Automation | Medium | 8-12 hours |
| Audio Capture in Docker | **Hard** | 12-16 hours |
| Whisper Integration | Easy | 4-6 hours |
| Note Generation | Easy | 6-8 hours |
| API/Backend | Easy | 6-8 hours |
| Testing & Debugging | Medium | 16-24 hours |

**Total Estimated Time: 54-78 hours**

### Hardest Parts:
1. **Audio capture in headless Docker** - Requires PulseAudio/Xvfb setup
2. **Google Meet bot detection** - Need to avoid being flagged
3. **Profile persistence** - Chrome profile management across restarts

### Easiest Parts:
1. Whisper integration (well-documented)
2. Note generation (your expertise)
3. Basic Docker deployment

---

## 5. **PROJECT PLAN - With Claude Code**

### Phase 1: Foundation (Week 1)
**Duration: 8-12 hours**

**Tasks:**
1. Set up Oracle Cloud account & VM
2. Install Docker + Docker Compose
3. Create base Dockerfile with Chrome + dependencies
4. Test headless Chrome in Docker
5. Set up project structure

**Claude Code will:**
- Generate Dockerfile and docker-compose.yml
- Create setup scripts
- Write installation documentation

**You will:**
- Create Oracle Cloud account
- SSH into server and run scripts
- Provide feedback on setup

---

### Phase 2: Browser Automation (Week 1-2)
**Duration: 12-16 hours**

**Tasks:**
1. Create bot Gmail account manually
2. Write Puppeteer script to join Google Meet
3. Handle permissions (mic, camera)
4. Save and load Chrome profile
5. Test meeting join flow

**Claude Code will:**
- Write Puppeteer automation scripts
- Create profile management utilities
- Handle error cases and retries

**You will:**
- Test with real Google Meet links
- Provide feedback on bot behavior
- Adjust timing/delays if needed

---

### Phase 3: Audio Capture (Week 2)
**Duration: 12-16 hours** ⚠️ **MOST COMPLEX**

**Tasks:**
1. Set up Xvfb (virtual display)
2. Configure PulseAudio virtual sink
3. Capture audio stream with FFmpeg
4. Save audio files (WAV/MP3)
5. Test audio quality

**Claude Code will:**
- Write audio capture scripts
- Configure PulseAudio settings
- Create FFmpeg recording pipeline

**You will:**
- Test audio recordings
- Verify audio quality
- Troubleshoot audio issues

---

### Phase 4: Transcription (Week 3)
**Duration: 6-8 hours**

**Tasks:**
1. Install Whisper in Docker
2. Process audio files through Whisper
3. Generate timestamped transcripts
4. Optimize model size vs accuracy

**Claude Code will:**
- Write Whisper integration code
- Create transcript processing pipeline
- Optimize performance

**You will:**
- Test transcription accuracy
- Choose Whisper model size
- Verify output format

---

### Phase 5: Note Generation (Week 3)
**Duration: 8-10 hours**

**Tasks:**
1. Design note structure/template
2. Write LLM prompts for note generation
3. Integrate local LLM or OpenAI API
4. Format notes (Markdown/PDF)
5. Add action items extraction

**Claude Code will:**
- Write note generation logic
- Create LLM integration
- Design note templates
- Build formatting utilities

**You will:**
- Define note requirements
- Test note quality
- Refine prompts

---

### Phase 6: API & Integration (Week 4)
**Duration: 8-10 hours**

**Tasks:**
1. Create FastAPI/Express backend
2. API endpoints for:
   - Start bot with meeting link
   - Check status
   - Retrieve notes
3. Database for meeting records
4. Basic authentication

**Claude Code will:**
- Build REST API
- Create database models
- Write API documentation

**You will:**
- Test API endpoints
- Define authentication needs
- Provide feedback

---

### Phase 7: Testing & Refinement (Week 4-5)
**Duration: 16-20 hours**

**Tasks:**
1. End-to-end testing
2. Handle edge cases
3. Improve reliability
4. Optimize resource usage
5. Add logging/monitoring
6. Documentation

**Claude Code will:**
- Write test cases
- Add error handling
- Create monitoring scripts
- Write user documentation

**You will:**
- Run real meeting tests
- Identify issues
- Prioritize fixes

---

## 6. **TIMELINE SUMMARY**

### Conservative Estimate (Working 2-3 hours/day)
- **Phase 1**: Days 1-3
- **Phase 2**: Days 4-8
- **Phase 3**: Days 9-14
- **Phase 4**: Days 15-17
- **Phase 5**: Days 18-21
- **Phase 6**: Days 22-25
- **Phase 7**: Days 26-35

**Total Duration: 5-6 weeks (35-40 days)**

### Aggressive Estimate (Working 4-6 hours/day)
**Total Duration: 3-4 weeks (20-25 days)**

---

## 7. **TECH STACK - Final Recommendation**

```yaml
Infrastructure:
  - Platform: Oracle Cloud Free Tier
  - OS: Ubuntu 22.04 LTS (ARM64)
  - Container: Docker + Docker Compose

Browser Automation:
  - Library: Puppeteer (Node.js)
  - Browser: Chromium (headless)
  - Display: Xvfb

Audio:
  - Virtual Audio: PulseAudio
  - Recording: FFmpeg
  - Format: WAV → MP3

Transcription:
  - Engine: Whisper (medium model)
  - Language: Python
  - Processing: Batch after meeting

Note Generation:
  - Option 1: OpenAI GPT-4 API (better quality)
  - Option 2: Local Llama 3.1 8B (free, slower)
  - Format: Markdown

Backend:
  - Framework: FastAPI (Python)
  - Database: PostgreSQL
  - Storage: Local files + DB records

Frontend (Optional):
  - Framework: Next.js
  - Deployment: Vercel free tier
```

---

## 8. **RISKS & MITIGATION**

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Google detects bot | Medium | High | Use real profile, human-like behavior |
| Audio capture fails | Medium | High | Extensive testing, fallback methods |
| Resource constraints | Low | Medium | Optimize models, use smaller Whisper |
| Transcription accuracy | Low | Medium | Test different Whisper models |
| Oracle Cloud limits | Low | Low | Monitor usage, have AWS backup |

---

## 9. **NEXT STEPS - Starting Plan**

### Immediate Actions (This Week):
1. **Create Oracle Cloud account** (you)
2. **Set up VM and SSH access** (you)
3. **Start Phase 1 with Claude Code** (both)
4. **Create bot Gmail account** (you)

### First Claude Code Session:
```
Goals:
1. Generate project structure
2. Create Dockerfile and setup scripts
3. Write basic Puppeteer script
4. Test Chrome in headless mode
```

---

## 10. **FINAL RECOMMENDATION**

**GO FOR IT!** Here's why:

✅ **Feasible**: Technology is proven, you have the skills  
✅ **Affordable**: $0-5/month with Oracle Cloud  
✅ **Valuable**: Real product, portfolio piece  
✅ **Learning**: DevOps, audio processing, LLM integration  
✅ **Timeline**: 3-6 weeks is reasonable  

**This project will:**
- Strengthen your AI engineering portfolio
- Give you hands-on experience with production deployments
- Create a real product you can showcase or monetize
- Combine all your skills (AI, full-stack, DevOps)

---

## Ready to Start?

**Say the word and we can begin with:**
1. Oracle Cloud setup guide
2. Project repository structure
3. First Claude Code session for Docker setup

**Which would you like to start with?**
# Meeting Bot System - Complete Architecture & Quick Build Plan

## 1. **WHAT IS HEADLESS BROWSER? (Simple Explanation)**

### Normal Browser (What you use daily):
```
┌─────────────────────────┐
│   Chrome Window         │
│  ┌─────────────────┐   │
│  │  Google.com     │   │ ← You SEE this
│  │                 │   │
│  │  [Search Box]   │   │ ← You CLICK here
│  └─────────────────┘   │
│   [Tabs] [Menu]        │
└─────────────────────────┘
```

### Headless Browser (What bot uses):
```
┌─────────────────────────┐
│   NO VISIBLE WINDOW     │
│                         │
│  Chrome runs in         │ ← Nothing visible
│  background             │
│                         │
│  Code controls it       │ ← Bot CLICKS for you
│  Bot "sees" HTML        │
└─────────────────────────┘
```

**Think of it like:** A robot using Chrome but without showing the screen. The browser still works, loads pages, clicks buttons - you just don't see it happening.

### Chrome Profile Explanation:
```
Normal Chrome Profile:
C:/Users/Ghulam/AppData/Local/Google/Chrome/
├── Cookies
├── Login Sessions  ← Gmail stays logged in
├── History
└── Settings

Bot Chrome Profile (Same thing!):
/home/bot/chrome-profile/
├── Cookies         ← Bot's Gmail login saved here
├── Login Sessions  ← Bot stays logged in
├── History
└── Settings
```

When you save the profile folder, the bot stays logged into Gmail forever (until you clear it).

---

## 2. **COMPLETE SYSTEM DIAGRAM**

```
┌──────────────────────────────────────────────────────────────┐
│                    YOUR LOCAL MACHINE                         │
│                                                               │
│  ┌────────────────────────────────────────────────────────┐ │
│  │               DOCKER CONTAINER                         │ │
│  │                                                        │ │
│  │  ┌──────────────────────────────────────────┐        │ │
│  │  │  HEADLESS CHROME (Puppeteer)            │        │ │
│  │  │  - Running invisibly                    │        │ │
│  │  │  - Bot Gmail logged in                  │        │ │
│  │  │  - Chrome Profile saved                 │        │ │
│  │  └──────────────────────────────────────────┘        │ │
│  │           ↓                                           │ │
│  │  ┌──────────────────────────────────────────┐        │ │
│  │  │  STEP 1: Receive Meeting Link           │        │ │
│  │  │  Input: https://meet.google.com/abc-xyz │        │ │
│  │  └──────────────────────────────────────────┘        │ │
│  │           ↓                                           │ │
│  │  ┌──────────────────────────────────────────┐        │ │
│  │  │  STEP 2: Bot Opens Link                 │        │ │
│  │  │  - Puppeteer navigates to URL            │        │ │
│  │  │  - Page loads in headless Chrome         │        │ │
│  │  └──────────────────────────────────────────┘        │ │
│  │           ↓                                           │ │
│  │  ┌──────────────────────────────────────────┐        │ │
│  │  │  STEP 3: Auto-Click "Join Now"          │        │ │
│  │  │  - Bot finds button by selector          │        │ │
│  │  │  - Clicks it automatically               │        │ │
│  │  │  - Bot enters meeting                    │        │ │
│  │  └──────────────────────────────────────────┘        │ │
│  │           ↓                                           │ │
│  │  ┌──────────────────────────────────────────┐        │ │
│  │  │  STEP 4: AUDIO CAPTURE                  │        │ │
│  │  │  ┌────────────────────────────────┐     │        │ │
│  │  │  │ PulseAudio (Virtual Mic)       │     │        │ │
│  │  │  │ Captures Chrome's audio        │     │        │ │
│  │  │  └────────────────────────────────┘     │        │ │
│  │  │           ↓                              │        │ │
│  │  │  ┌────────────────────────────────┐     │        │ │
│  │  │  │ FFmpeg Records Audio           │     │        │ │
│  │  │  │ Saves as: meeting.wav          │     │        │ │
│  │  │  └────────────────────────────────┘     │        │ │
│  │  └──────────────────────────────────────────┘        │ │
│  │           ↓                                           │ │
│  │  ┌──────────────────────────────────────────┐        │ │
│  │  │  STEP 5: TRANSCRIPTION (Whisper)        │        │ │
│  │  │  Input: meeting.wav                      │        │ │
│  │  │  Process: Whisper converts speech → text │        │ │
│  │  │  Output: transcript.txt                  │        │ │
│  │  │  [00:00] John: Hello everyone            │        │ │
│  │  │  [00:05] Sarah: Let's start the meeting  │        │ │
│  │  └──────────────────────────────────────────┘        │ │
│  │           ↓                                           │ │
│  │  ┌──────────────────────────────────────────┐        │ │
│  │  │  STEP 6: NOTE GENERATION (Qwen)         │        │ │
│  │  │  Input: transcript.txt                   │        │ │
│  │  │  Process: Qwen LLM creates summary       │        │ │
│  │  │  Output: notes.md                        │        │ │
│  │  │  # Meeting Notes                         │        │ │
│  │  │  ## Summary: Discussed project timeline  │        │ │
│  │  │  ## Action Items: Complete by Friday     │        │ │
│  │  └──────────────────────────────────────────┘        │ │
│  │           ↓                                           │ │
│  │  ┌──────────────────────────────────────────┐        │ │
│  │  │  STEP 7: OUTPUT                          │        │ │
│  │  │  - Save notes.md to /outputs/            │        │ │
│  │  │  - You can read it anytime               │        │ │
│  │  └──────────────────────────────────────────┘        │ │
│  │                                                        │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                               │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  YOUR FILES (On your machine)                         │ │
│  │  /home/ghulam/meeting-bot/                            │ │
│  │  ├── audio/meeting.wav        ← Recorded audio        │ │
│  │  ├── transcripts/transcript.txt ← Whisper output      │ │
│  │  └── notes/notes.md            ← Final notes          │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                               │
└──────────────────────────────────────────────────────────────┘
```

---

## 3. **HOW BOT JOINS MEETING - Step by Step**

```javascript
// This is what happens in code:

// 1. Start Chrome (headless)
const browser = await puppeteer.launch({
  headless: true,  // No window shown
  userDataDir: './bot-profile'  // Saved Gmail login
});

// 2. Open new page
const page = await browser.newPage();

// 3. Go to meeting link
await page.goto('https://meet.google.com/abc-xyz-def');

// 4. Wait for page to load
await page.waitForTimeout(3000);

// 5. Find and click "Join now" button
await page.click('button[aria-label="Join now"]');

// 6. Bot is now in the meeting!
// Audio starts recording automatically

// 7. Wait for meeting to end (or set timer)
await page.waitForTimeout(3600000); // 1 hour

// 8. Leave meeting
await browser.close();
```

---

## 4. **FOLDER STRUCTURE**

```
meeting-bot/
├── bot-profile/              ← Chrome profile (Gmail login saved)
│   ├── Default/
│   │   ├── Cookies
│   │   └── Sessions
├── scripts/
│   ├── join_meeting.js       ← Puppeteer code
│   ├── capture_audio.sh      ← Audio recording script
│   ├── transcribe.py         ← Whisper transcription
│   └── generate_notes.py     ← Qwen note generation
├── outputs/
│   ├── audio/
│   │   └── meeting_2026-01-26.wav
│   ├── transcripts/
│   │   └── transcript_2026-01-26.txt
│   └── notes/
│       └── notes_2026-01-26.md
├── Dockerfile
├── docker-compose.yml
└── run.sh                    ← Main script to run everything
```

---

## 5. **2-HOUR QUICK BUILD PLAN** ⚡

### **Hour 1: Setup + Basic Bot (0:00 - 1:00)**

**Minutes 0-20: Environment Setup**
- Install Docker Desktop (if not installed)
- Install Node.js
- Create project folder
- Install Puppeteer: `npm install puppeteer`

**Minutes 20-40: Create Bot Gmail**
- Create new Gmail account manually
- Save credentials
- Test login in normal Chrome

**Minutes 40-60: First Meeting Join Test**
- Write basic Puppeteer script
- Save Chrome profile
- Test joining a Google Meet (your own test meeting)

### **Hour 2: Audio + Transcription (1:00 - 2:00)**

**Minutes 60-80: Audio Recording**
- Set up FFmpeg
- Record meeting audio
- Save as WAV file

**Minutes 80-100: Transcription**
- Install Whisper: `pip install openai-whisper`
- Transcribe audio file
- Save transcript

**Minutes 100-120: Note Generation**
- Use Qwen/OpenAI API
- Generate summary from transcript
- Save as markdown

---

## 6. **CONSTITUTION FOR CLAUDE CODE** (Specification Document)

```markdown
# Meeting Bot - Claude Code Specification

## Project Goal
Build a bot that joins Google Meet, records audio, transcribes, and generates notes.

## Technical Requirements

### 1. Browser Automation
- Use: Puppeteer (Node.js)
- Headless: Yes
- Profile persistence: Required
- Actions:
  * Navigate to Google Meet URL
  * Auto-click "Join now" button
  * Stay in meeting for X minutes
  * Leave meeting gracefully

### 2. Audio Capture
- Tool: FFmpeg
- Format: WAV (16kHz, mono)
- Duration: Meeting length
- Storage: ./outputs/audio/

### 3. Transcription
- Engine: Whisper (medium model)
- Input: WAV file
- Output: TXT with timestamps
- Format: [HH:MM:SS] Speaker: Text
- Storage: ./outputs/transcripts/

### 4. Note Generation
- LLM: Qwen/OpenAI API
- Input: Transcript TXT
- Output: Markdown file
- Sections required:
  * Meeting Summary
  * Key Discussion Points
  * Action Items
  * Full Transcript
- Storage: ./outputs/notes/

### 5. Docker Configuration
- Base: Ubuntu 22.04
- Packages: Chrome, FFmpeg, Python, Node.js
- Volumes: 
  * ./bot-profile (Chrome profile)
  * ./outputs (results)
- Ports: None needed (runs locally)

## File Structure
```
meeting-bot/
├── scripts/
│   ├── join_meeting.js
│   ├── capture_audio.sh
│   ├── transcribe.py
│   └── generate_notes.py
├── outputs/
├── bot-profile/
├── Dockerfile
└── run.sh
```

## Constraints
- Local deployment only (no cloud for now)
- Google Meet only (not Zoom/Teams)
- Single meeting at a time
- Maximum meeting length: 2 hours
- No video recording (audio only)

## Success Criteria
1. Bot successfully joins meeting via link
2. Audio is recorded clearly
3. Transcription accuracy > 85%
4. Notes are well-formatted and useful
5. Entire process runs automatically
6. Output files saved correctly

## Code Requirements
- Error handling for network issues
- Logging for debugging
- Clean shutdown on meeting end
- Profile backup mechanism
- Clear documentation

## Testing Checklist
- [ ] Bot can open Google Meet link
- [ ] Bot clicks "Join now" automatically
- [ ] Audio recording works
- [ ] Whisper transcription produces readable text
- [ ] Notes contain all required sections
- [ ] Files save to correct locations
- [ ] Bot leaves meeting properly
- [ ] Works inside Docker container

## Phase 1 Deliverables (First 2 Hours)
1. Working Puppeteer script to join meeting
2. Chrome profile saved and reusable
3. Basic audio recording working
4. Whisper transcription functional
5. Simple note generation (even basic)

## Non-Goals (For Later)
- Multi-meeting support
- Real-time transcription
- Speaker identification
- Cloud deployment
- Web UI
```

---

## 7. **QUICK START COMMANDS**

```bash
# 1. Create project
mkdir meeting-bot
cd meeting-bot

# 2. Install dependencies
npm init -y
npm install puppeteer

# 3. Install Python tools
pip install openai-whisper

# 4. Create folders
mkdir -p scripts outputs/audio outputs/transcripts outputs/notes bot-profile

# 5. Run test (after Claude Code creates scripts)
node scripts/join_meeting.js
```

---

## 8. **WHAT CLAUDE CODE WILL CREATE**

### File 1: `scripts/join_meeting.js`
```javascript
// Puppeteer script to join Google Meet
// - Opens meeting link
// - Clicks join button
// - Stays for duration
// - Closes
```

### File 2: `scripts/capture_audio.sh`
```bash
# FFmpeg command to record audio
# Runs alongside meeting
```

### File 3: `scripts/transcribe.py`
```python
# Whisper transcription
# Processes audio → text
```

### File 4: `scripts/generate_notes.py`
```python
# Qwen/OpenAI integration
# Creates formatted notes
```

### File 5: `run.sh`
```bash
# Master script
# Runs all steps in sequence
```

### File 6: `Dockerfile`
```dockerfile
# Container setup
# All dependencies
```

---

## 9. **READY TO START?**

I'll create all the code files with Claude Code. We'll start with:

1. **Puppeteer script** - Bot joins meeting
2. **Audio recording** - Captures sound
3. **Whisper integration** - Transcribes
4. **Note generator** - Uses Qwen

**Shall I begin creating the code now?** 

We'll build it step by step and test each part. With 2-3 hours of focus, we can get a working prototype.

**Next step: Should I start generating the code files?**