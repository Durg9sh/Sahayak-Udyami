import { useEffect, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

const EXAMPLES = [
  "I am a 34 year old woman from Maharashtra, SC category. I want to start a small garment manufacturing unit. My family income is 2 lakh per year and I need a loan of ₹15 lakh. I want the lowest interest.",
  "I sell vegetables from a cart (street vendor). I am 41 years old. I need about ₹20,000 as working capital, quick and easy process.",
  "मैं एक महिला हूँ, अनुसूचित जाति, उम्र 29 साल, सिलाई का काम करती हूँ, कम ब्याज चाहिए",
];

export default function Matcher() {
  const location = useLocation();
  const navigate = useNavigate();
  const [text, setText] = useState(location.state?.text || "");
  const [listening, setListening] = useState(false);
  const [voiceLang, setVoiceLang] = useState("en-IN");
  const recogRef = useRef(null);
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;

  useEffect(() => {
    if (location.state?.text) setText(location.state.text);
  }, [location.state?.text]);

  const next = (event) => {
    event.preventDefault();
    navigate("/preferences", { state: { text: text.trim() } });
  };

  const toggleMic = () => {
    if (!SpeechRec) return;
    if (listening) {
      recogRef.current?.stop();
      return;
    }
    const rec = new SpeechRec();
    rec.lang = voiceLang;
    rec.interimResults = false;
    rec.onresult = (event) => {
      const said = event.results[0][0].transcript;
      setText((current) => (current ? `${current} ${said}` : said));
    };
    rec.onend = () => setListening(false);
    rec.onerror = () => setListening(false);
    recogRef.current = rec;
    setListening(true);
    rec.start();
  };

  return (
    <div className="matcher-page wizard-page">
      <header className="wizard-header">
        <span className="eyebrow">STEP 1 OF 2</span>
        <h1>Tell us about your business</h1>
        <p>Share your plan in your own words. English, Hindi or Hinglish all work.</p>
        <ol className="wizard-progress" aria-label="Matching steps">
          <li className="current"><span>1</span> Your business</li>
          <li><span>2</span> Preferences</li>
        </ol>
      </header>

      <section className="card matcher-card wizard-card">
        <form onSubmit={next} className="stack-sm">
          <label className="field" htmlFor="business-story">What are you planning, and what support do you need?</label>
          <textarea
            id="business-story"
            rows={5}
            value={text}
            onChange={(event) => setText(event.target.value)}
            placeholder="For example: I’m planning a garment business in Maharashtra and need a ₹5 lakh loan..."
            maxLength={4000}
            required
          />
          <div className="input-meta">
            <span className="hint">Age, state, business type and funding amount help us find relevant options.</span>
            <span className="hint">{text.length}/4000</span>
          </div>

          {SpeechRec && (
            <div className="voice-controls">
              <label className="field">
                Speak in
                <select value={voiceLang} onChange={(event) => setVoiceLang(event.target.value)} aria-label="Voice language">
                  <option value="en-IN">English</option>
                  <option value="hi-IN">Hindi</option>
                </select>
              </label>
              <button type="button" className={`btn btn-ghost ${listening ? "listening" : ""}`} onClick={toggleMic}>
                {listening ? "Stop listening" : "Speak"}
              </button>
            </div>
          )}

          <button className="btn btn-primary btn-block matcher-submit" disabled={!text.trim()}>
            Continue to preferences <span aria-hidden="true">→</span>
          </button>
        </form>
      </section>

      <details className="examples">
        <summary>Need a starting point? Use an example</summary>
        <div className="stack-sm">
          {EXAMPLES.map((example) => (
            <button type="button" key={example} className="example" onClick={() => setText(example)}>
              {example}
            </button>
          ))}
        </div>
      </details>
      <p className="privacy-note"><span aria-hidden="true">✓</span> Your details are checked against scheme rules, not guessed by AI.</p>
    </div>
  );
}
