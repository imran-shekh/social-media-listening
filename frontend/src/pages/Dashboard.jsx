import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../api/axios";
import "./Dashboard.css";

export default function Dashboard() {
  const navigate = useNavigate();
  const name = localStorage.getItem("name") || "User";

  const [keywords, setKeywords] = useState([]);
  const [accounts, setAccounts] = useState([]);
  const [mentions, setMentions] = useState([]);

  const [keyword, setKeyword] = useState("");
  const [keywordPlatform, setKeywordPlatform] = useState("X");

  const [handle, setHandle] = useState("");
  const [accountPlatform, setAccountPlatform] = useState("X");

  // ---------- FETCH ----------
  const fetchKeywords = async () => {
    const res = await api.get("/keywords");
    setKeywords(res.data);
  };

  const fetchAccounts = async () => {
    const res = await api.get("/accounts");
    setAccounts(res.data);
  };

 const fetchMentions = async () => {
  if (keywords.length === 0) {
    setMentions([]);
    return;
  }

  let allMentions = [];

  for (const k of keywords) {
    try {
      const res = await api.get(`/mentions?keyword=${encodeURIComponent(k.keyword)}`);
      allMentions = [...allMentions, ...res.data];
    } catch (err) {
      if (err.response?.status === 400) {
        alert(err.response.data.detail);
      } else {
        console.error("Mentions fetch failed", err);
      }
    }
  }

  setMentions(allMentions);
};


  useEffect(() => {
    fetchKeywords();
    fetchAccounts();
  }, []);

  useEffect(() => {
    fetchMentions();
  }, [keywords]);

  // ---------- ACTIONS ----------
  const addKeyword = async (e) => {
    e.preventDefault();
    if (!keyword.trim()) return;

    await api.post("/keywords", {
      keyword,
      platform: keywordPlatform,
    });

    setKeyword("");
    setKeywordPlatform("Google News");
    fetchKeywords();
  };

  const addAccount = async (e) => {
    e.preventDefault();
    if (!handle.trim()) return;

    await api.post("/accounts", {
      handle,
      platform: accountPlatform,
    });

    setHandle("");
    fetchAccounts();
  };

  const deleteKeyword = async (id) => {
    if (!window.confirm("Delete this keyword?")) return;
    await api.delete(`/keywords/${id}`);
    fetchKeywords();
  };

  const deleteAccount = async (id) => {
    if (!window.confirm("Delete this account?")) return;
    await api.delete(`/accounts/${id}`);
    fetchAccounts();
  };

  const logout = () => {
    localStorage.clear();
    navigate("/", { replace: true });
  };

  // ---------- ANALYTICS ----------
  const totalKeywords = keywords.length;
  const totalAccounts = accounts.length;
  const totalMentions = mentions.length;

  const xKeywords = keywords.filter(k => k.platform === "X").length;
  const linkedinKeywords = keywords.filter(k => k.platform === "LinkedIn").length;

  // ---------- UI ----------
  return (
    <div className="dashboard">

      {/* HEADER */}
      <div className="header">
        <h2>Welcome, {name} 👋</h2>
        <button className="logout-btn" onClick={logout}>Logout</button>
      </div>

      {/* ANALYTICS */}
      <div className="analytics">
        <div className="analytics-card">
          <p>Total Keywords</p>
          <h2>{totalKeywords}</h2>
        </div>

        <div className="analytics-card">
          <p>Tracked Accounts</p>
          <h2>{totalAccounts}</h2>
        </div>

        <div className="analytics-card">
          <p>Total Mentions</p>
          <h2>{totalMentions}</h2>
        </div>

        {/* <div className="analytics-card">
          <p>Platform Split</p>
          <h2>X: {xKeywords} | GN: {linkedinKeywords} </h2>
        </div> */}
      </div>

      {/* KEYWORDS */}
      <div className="section card">
        <h3>🔑 Track Keywords</h3>

        <form className="form-row" onSubmit={addKeyword}>
          <input
            placeholder="Keyword"
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
          />
          <select
              value={keywordPlatform}
              onChange={(e) => setKeywordPlatform(e.target.value)}>
              <option value="Google News">Google News</option>
              <option value="X">X</option>
              <option value="LinkedIn">LinkedIn</option>
           </select>

          <button className="primary-btn">Add</button>
        </form>

        {keywords.length === 0 && <p className="muted">No keywords added</p>}

        {keywords.map(k => (
          <div className="list-item" key={k.id}>
            <span>{k.keyword} ({k.platform})</span>
            <button
              className="danger-btn"
              onClick={() => deleteKeyword(k.id)}
            >
              Delete
            </button>
          </div>
        ))}
      </div>

      {/* ACCOUNTS */}
      <div className="section card">
        <h3>👤 Track Accounts</h3>

        <form className="form-row" onSubmit={addAccount}>
          <input
            placeholder="Account handle"
            value={handle}
            onChange={(e) => setHandle(e.target.value)}
          />
          <select onChange={(e) => setAccountPlatform(e.target.value)}>
            <option value="X">X</option>
            <option value="LinkedIn">LinkedIn</option>
          </select>
          <button className="primary-btn">Track</button>
        </form>

        {accounts.length === 0 && <p className="muted">No accounts tracked</p>}

        {accounts.map(a => (
          <div className="list-item" key={a.id}>
            <span>@{a.handle} ({a.platform})</span>
            <button
              className="danger-btn"
              onClick={() => deleteAccount(a.id)}
            >
              Delete
            </button>
          </div>
        ))}
      </div>

      {/* MENTIONS */}
      <div className="section card">
  <h3>📰 News & Blog Mentions</h3>

  {mentions.length === 0 ? (
    <p>No mentions found</p>
  ) : (
    mentions.map((m, i) => (
      <div key={i} className="mention-item">
        <b>{m.keyword}</b>
        <p>{m.title}</p>
        <small>{m.source} • {m.published}</small>
        <br />
        <a href={m.url} target="_blank">Read article</a>
      </div>
    ))
  )}
</div>
    </div>
  );
}
