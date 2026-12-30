"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowLeft, Bot, ExternalLink, Globe, Loader2, Send, Sparkles } from "lucide-react";

type Turn = { role: "user" | "assistant"; content: string };
type Source = { title: string; url: string; snippet?: string; date?: string };
type ResearchAnswer = { answer: string; model?: string; response_id?: string; effort: string; sources: Source[] };

const EFFORTS = ["fast", "low", "medium", "high", "xhigh", "ultra"] as const;
type Effort = (typeof EFFORTS)[number];

const SUGGESTIONS = [
  "What are the latest GST compliance updates for Indian SMEs?",
  "Explain current RBI rules relevant to business banking.",
  "Research recent developments in Indian corporate taxation.",
  "Compare current accounting software options for small businesses.",
];

export default function WebResearchPage() {
  const [question, setQuestion] = useState("");
  const [effort, setEffort] = useState<Effort>("low");
  const [model, setModel] = useState("");
  const [history, setHistory] = useState<Turn[]>([]);
  const [answer, setAnswer] = useState<ResearchAnswer | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function research(value: string) {
    const q = value.trim();
    if (!q || loading) return;
    setLoading(true);
    setError("");
    setAnswer(null);
    try {
      const res = await fetch("/api/copilot/research", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: q,
          effort,
          ...(model.trim() ? { model: model.trim() } : {}),
          history,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error || "Research request failed.");
      setAnswer(data);
      setHistory((current) => [...current, { role: "user" as const, content: q }, { role: "assistant" as const, content: data.answer }].slice(-12));
      setQuestion("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Research request failed.");
    } finally {
      setLoading(false);
    }
  }

  function resetConversation() {
    setHistory([]);
    setAnswer(null);
    setError("");
  }

  return (
    <main className="min-h-screen bg-[#0a0a12] text-slate-100 relative overflow-hidden">
      <div className="pointer-events-none absolute inset-0 -z-10">
        <div className="absolute top-[-10%] left-[10%] h-[500px] w-[500px] rounded-full bg-sky-600/15 blur-[120px]" />
        <div className="absolute bottom-[-10%] right-[10%] h-[500px] w-[500px] rounded-full bg-teal-600/10 blur-[120px]" />
      </div>
      <div className="max-w-4xl mx-auto px-5 py-10">
        <Link href="/" className="inline-flex items-center gap-2 text-sm text-slate-400 hover:text-white mb-8"><ArrowLeft size={16} /> All modules</Link>
        <header className="mb-8">
          <h1 className="text-3xl font-semibold tracking-tight bg-gradient-to-r from-sky-300 to-teal-300 bg-clip-text text-transparent flex items-center gap-3"><Globe size={27} className="text-sky-300" /> Live Web Research</h1>
          <p className="text-slate-400 mt-2 text-sm">Perplexity Agent searches current external sources and returns cited research. It does not read or calculate your private ledger.</p>
        </header>

        <section className="rounded-2xl border border-white/10 bg-white/5 backdrop-blur-xl p-5 space-y-4">
          <div>
            <label className="block text-xs text-slate-400 mb-2">Research depth</label>
            <div className="flex flex-wrap gap-2">
              {EFFORTS.map((item) => <button key={item} onClick={() => setEffort(item)} className={`rounded-lg px-3 py-1.5 text-xs border transition ${effort === item ? "bg-sky-500/20 border-sky-400/40 text-sky-200" : "border-white/10 text-slate-400 hover:bg-white/5"}`}>{item}</button>)}
            </div>
          </div>
          <div>
            <label htmlFor="research-model" className="block text-xs text-slate-400 mb-2">Model override (optional)</label>
            <input id="research-model" value={model} onChange={(e) => setModel(e.target.value)} placeholder="e.g. openai/gpt-5.6-sol" className="w-full rounded-xl bg-black/30 border border-white/10 px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-sky-500/40" />
          </div>
          <div>
            <label htmlFor="research-question" className="block text-xs text-slate-400 mb-2">Your research question</label>
            <div className="flex flex-col sm:flex-row gap-2">
              <textarea id="research-question" value={question} onChange={(e) => setQuestion(e.target.value)} onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); research(question); } }} rows={3} maxLength={4000} placeholder="Ask about current finance, accounting, tax, GST, regulations or market developments…" className="flex-1 rounded-xl bg-black/30 border border-white/10 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-sky-500/40 resize-y" />
              <button onClick={() => research(question)} disabled={loading || question.trim().length < 1} className="sm:self-end rounded-xl px-5 py-3 bg-gradient-to-r from-sky-600 to-teal-600 hover:from-sky-500 hover:to-teal-500 disabled:opacity-50 flex items-center justify-center gap-2 text-sm font-medium"><Send size={16} /> Research</button>
            </div>
          </div>
          {history.length > 0 && <button onClick={resetConversation} className="text-xs text-slate-400 hover:text-white underline underline-offset-4">Start a new research conversation</button>}
        </section>

        {history.length === 0 && !answer && <section className="mt-6 grid sm:grid-cols-2 gap-3">{SUGGESTIONS.map((suggestion) => <button key={suggestion} onClick={() => { setQuestion(suggestion); research(suggestion); }} className="text-left rounded-xl border border-white/10 bg-white/[0.03] hover:bg-white/[0.07] p-4 text-sm text-slate-300 transition">{suggestion}</button>)}</section>}
        {loading && <div className="mt-6 rounded-xl border border-sky-400/20 bg-sky-500/5 p-5 flex items-center gap-3 text-sm text-sky-200"><Loader2 size={18} className="animate-spin" /> Searching current web sources and preparing an answer…</div>}
        {error && <div role="alert" className="mt-6 rounded-xl border border-red-400/30 bg-red-500/10 p-4 text-sm text-red-200">{error}</div>}

        {answer && <section className="mt-6 rounded-2xl border border-white/10 bg-white/5 backdrop-blur-xl p-5 space-y-5">
          <div className="flex items-center justify-between flex-wrap gap-2"><div className="flex items-center gap-2 text-sm text-teal-200"><Sparkles size={16} /> Web-grounded answer</div><span className="text-xs text-slate-500">{answer.model || "Perplexity Agent"} · {answer.effort} effort</span></div>
          <div className="whitespace-pre-wrap text-sm leading-7 text-slate-200">{answer.answer}</div>
          {answer.sources?.length > 0 && <div className="border-t border-white/10 pt-4"><h2 className="text-sm font-medium mb-3">Sources ({answer.sources.length})</h2><div className="space-y-2">{answer.sources.map((source) => <a key={source.url} href={source.url} target="_blank" rel="noopener noreferrer" className="block rounded-xl border border-white/10 bg-black/20 p-3 hover:bg-white/5 transition"><span className="flex items-center gap-2 text-sm text-sky-200">{source.title}<ExternalLink size={13} /></span>{source.date && <span className="block text-[11px] text-slate-500 mt-1">{source.date}</span>}{source.snippet && <span className="block text-xs text-slate-400 mt-1">{source.snippet}</span>}</a>)}</div></div>}
        </section>}
        <p className="text-[11px] text-slate-600 mt-6 flex items-center gap-2"><Bot size={13} /> AI research may be incomplete. Verify important compliance decisions against official sources and qualified professionals.</p>
      </div>
    </main>
  );
}
