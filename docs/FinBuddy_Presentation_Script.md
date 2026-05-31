# FinBuddy — Final Presentation Script

**Target length:** ~10 minutes (±1) · 15 slides · ~1,250 words
**Tip:** Speak at a relaxed pace (~125 wpm). The same script is embedded in each slide's *Notes* pane in `FinBuddy_Presentation.pptx`, so you can read it from Presenter View.

| # | Slide | Time | Running |
|---|-------|------|---------|
| 1 | Title | 0:35 | 0:35 |
| 2 | The Problem | 0:55 | 1:30 |
| 3 | The Opportunity | 0:45 | 2:15 |
| 4 | HAI Guidelines | 0:55 | 3:10 |
| 5 | Three Stages | 0:25 | 3:35 |
| 6 | Stage 1 · Figma | 0:45 | 4:20 |
| 7 | Stage 2 · Streamlit + AI | 0:55 | 5:15 |
| 8 | Demo · Dashboard & Fin | 0:45 | 6:00 |
| 9 | Demo · Transactions | 0:40 | 6:40 |
| 10 | Demo · Reports & Retirement | 0:40 | 7:20 |
| 11 | Demo · Learn & Settings | 0:40 | 8:00 |
| 12 | Evaluation | 0:55 | 8:55 |
| 13 | Limitations & Ethics | 0:40 | 9:35 |
| 14 | Future & Takeaway | 0:30 | 10:05 |
| 15 | Thank You / Q&A | — | — |

---

## Slide 1 — Title  *(0:35)*
Hi everyone, I'm **[name]** and I'm going to walk you through **FinBuddy** — an explainable-AI budgeting app built for Gen Z. Over the next ten minutes I'll cover the problem I set out to solve, the Human-AI interaction principles I designed around, the two prototyping stages — a high-fidelity Figma mockup and a working Streamlit app powered by local AI models — a quick demo, and what I learned from evaluating it. Let's start with why this matters.

## Slide 2 — The Problem  *(0:55)*
First, the problem. **Gen Z has the lowest financial literacy of any generation** — only **31%** could answer at least half of the questions on the TIAA Institute's personal-finance index, compared to **52% of Gen X**. At the same time, online shopping, social media, and Buy-Now-Pay-Later are constantly nudging them to overspend, and many are turning to riskier forms of investing instead of safer options. On top of that, traditional budgeting feels like a chore — you have to manually sort every transaction — which is exactly what discourages busy young people from sticking with it. The key thing I learned here is that **the barrier isn't just knowledge, it's friction and motivation.**

## Slide 3 — The Opportunity  *(0:45)*
So why build something new? Plenty of budgeting apps exist, but they tend to be too technical, boring, one-size-fits-all, and they make you do a lot of manual entry. FinBuddy's idea is to combine everything a Gen Z user needs into **one approachable "buddy"**: budgeting tools, a conversational AI chatbot named **Fin**, automatic transaction categorization so the user doesn't sort everything by hand, personalized insights from their real spending, and bite-sized financial-literacy lessons. The framing matters — it's a buddy that *coaches* you, not a spreadsheet that judges you.

## Slide 4 — HAI Guidelines  *(0:55)*
Before designing screens, I grounded the project in six **Human-AI Interaction guidelines**. *Human-in-the-loop:* the AI categorizes transactions, but the user reviews and corrects them before they're saved. *Explainable AI,* which can be toggled on or off, shows how Fin reached an answer. *Mixed-initiative:* either the user or Fin can start a conversation. It's an *AI-infused system* — AI is woven throughout, not bolted on. The back end returns a *confidence score* for each classification. And *Value Sensitive Design* means data stays private and users can export or delete it anytime. What I learned at this stage is that **trust isn't a feature you add at the end — it has to be designed into every interaction.**

## Slide 5 — Three Stages  *(0:25)*
I'll walk through the project in the same three stages I built it. **Stage one: design** — a high-fidelity prototype in Figma. **Stage two: build** — turning that into a working Streamlit app with a real AI proof of concept running local language models. And **stage three: evaluate** — usability testing. I'll share what I learned at each.

## Slide 6 — Stage 1 · Figma  *(0:45)*
Stage one was the **Figma prototype** — a high-fidelity, *clickable* mockup. You can press buttons and tabs and it navigates just like the real thing, because that's the closest match to how someone would actually use the app. I mapped out every screen and, importantly, designed **Fin into every page** as a persistent panel rather than a separate tab. I also planned feedback loops early — users can rate Fin's answers *Helpful, Not Helpful,* or *Inaccurate.* What I learned: **designing the full flow before writing code surfaced layout and trust problems while they were still cheap to fix.**

## Slide 7 — Stage 2 · Streamlit + AI  *(0:55)*
Stage two was the working build in **Streamlit**, which let me wire the AI directly into the front end and run it all locally for the demo. Since the OpenAI and Anthropic APIs needed a paid subscription, I used **Ollama** to run models locally — a **llama3.2 vision** model for reading receipts and **llama3.1 8B** for the chatbot, both small compared to commercial models. The vision model classifies a photo of a receipt into a budget category. Fin is an **agentic chatbot**: a system prompt tells it how to help, and it has *tools* — like a cost calculator — so numbers are deterministic. That's the key lesson: **LLMs are bad at exact math, so give the agent a tool instead of trusting it to calculate.** Responses come back in JSON mode, which separates the answer from the reasoning steps that power the explainability.

## Slide 8 — Demo · Dashboard & Fin  *(0:45)*
Now a quick tour. This is the **Dashboard**, the default view. It shows a financial health score, weekly budget progress, and savings and retirement goals at a glance. Get close to your weekly limit and a warning appears. The AI summarizes your situation and gives a *Tip of the Week.* And notice **Fin lives on every page** — either you or Fin can start the conversation. You can type a question, click a suggested prompt, and rate the answers. There's also a clear disclaimer: Fin is for budgeting and literacy only, **not financial advice.**

## Slide 9 — Demo · Transactions  *(0:40)*
This is the **Transactions** screen — where data comes in. You can upload a PDF or Excel file, snap a **photo of a receipt**, or enter something manually. The AI then auto-classifies each transaction into one of eight categories. But — **human-in-the-loop** in action — nothing is final until you review it. The edit buttons are obvious and easy to reach, so fixing a wrong category takes a second, and that feedback helps the system avoid repeating the mistake. Users are also reminded their data is confidential and deletable anytime.

## Slide 10 — Demo · Reports & Retirement  *(0:40)*
The **Reports** screen visualizes spending by category as a donut chart and lets you compare this week against last month or the last three months, so you can see your trend. The AI writes a short weekly recap and some encouragement. There's also a **retirement projection** — and I want to highlight that this is deliberately **NOT AI**. It's a rule-based compound-interest formula. I separated the deterministic math from the AI on purpose, because for numbers people need to trust, **a formula is more reliable than a language model.**

## Slide 11 — Demo · Learn & Settings  *(0:40)*
Two more screens. The **Learn** section has short, beginner-friendly articles on things like high-yield savings accounts, credit, BNPL, and 401(k)s. Each shows its length and difficulty — seeing "only three minutes" is encouraging for a generation juggling work, school, and a social life. And **Settings** is where users take control: toggle the **explainability** on or off, change Fin's **tone** from encouraging to neutral to strict — some people want a buddy that's tougher on them — set their weekly budget limit, which syncs across the app, and export or delete their data and account.

## Slide 12 — Evaluation  *(0:55)*
Stage three: **evaluation.** A few clear takeaways. Navigation is effortless — clicking a section jumps you there instantly. Fin answers accurately and conversationally. To test it, I asked something that *wasn't* a pre-made prompt — *"What is a HYSA?"* — and Fin replied: *"Think of a HYSA as a safe spot to stash cash while earning some extra interest. Would you consider opening one?"* When I said **yes**, it started recommending where to open one. That back-and-forth is the **"Buddy" effect.** The explainability helped too — short, summarized reasoning, not walls of text — and letting users choose Fin's tone made it feel personal and more engaging.

## Slide 13 — Limitations & Ethics  *(0:40)*
Being honest about **limitations**: you can't link a real bank account — that needs a heavier security layer I left out for an educational prototype. Chat history isn't saved across sessions; it persists within a host session but is lost on refresh. And there's always a hallucination risk — which is exactly why human-in-the-loop review exists. On **ethics**: financial data is deeply personal, so it's never shared, users fully own it and can export or delete everything, the app is transparent about when AI is and isn't used, and a disclaimer makes clear this isn't a replacement for a financial advisor.

## Slide 14 — Future & Takeaway  *(0:30)*
Looking ahead: link real bank accounts so transactions import automatically; add user accounts so data and chat persist; upgrade Fin into a **RAG agent** that looks up documents and the web for better accuracy; and build a **mobile** version. The big takeaway: **a transparent, personalized, explainable AI buddy can genuinely help Gen Z build healthier money habits, grow their financial literacy, and even retire early.**

## Slide 15 — Thank You / Q&A
That's FinBuddy — **thank you!** I'm happy to take questions.

---

## Anticipated Q&A (be ready for these)
- **Why local models instead of GPT or Claude?** Cost (no subscription) and privacy — financial data never leaves the machine.
- **How do you know the AI is accurate / how do you handle hallucinations?** Human-in-the-loop review, confidence scores on classification, and tools for the math.
- **Why isn't the retirement projection AI?** A deterministic formula is more trustworthy for numbers; LLMs are unreliable at exact calculation.
- **How would you measure success with real users?** Track retention (do they keep budgeting?) and whether literacy/spending habits improve over time.
- **Why is explainability optional (toggle)?** Respects user control — some want the reasoning, some find it noise; either way they choose.
- **What was the hardest part?** Wiring a local agentic LLM into the UI and getting reliable, parseable (JSON) output that separates answer from reasoning.
