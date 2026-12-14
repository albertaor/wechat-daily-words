// Cloudflare Worker: send today's Server酱 push at 08:00 Asia/Shanghai.
//
// Deploy:
//   cd deploy/cloudflare
//   npx wrangler secret put SERVERCHAN_SENDKEY
//   npx wrangler deploy
//
// Cron (UTC): 0 0 * * *  ==  08:00 Asia/Shanghai.

function shanghaiDate() {
  const now = new Date(Date.now() + 8 * 60 * 60 * 1000);
  return now.toISOString().slice(0, 10);
}

function trimBase(url) {
  return url.endsWith("/") ? url : url + "/";
}

function buildMarkdown(payload, base) {
  const words = payload.words || [];
  const reviews = payload.reviews || [];
  const reviewCount = payload.review_count || reviews.length;
  const lines = [
    `### ${payload.date_cn} · 晨间十词`,
    "",
    `> ${payload.weekday} · ${payload.exam_label || "考研 / 雅思 / 托福"} · ${words.length} 个新词` +
      (reviewCount ? ` · ${reviewCount} 个复习词` : ""),
    "",
  ];

  words.forEach((w, index) => {
    lines.push(
      `${index + 1}. **${w.word}** \`${w.ipa}\` ${w.pos} ${w.meaning}  `,
      `   词根：${w.root}  `,
      `   例句：${w.phrase}  `,
      `   \`${w.phrase_ipa}\``
    );
  });

  if (reviewCount) {
    lines.push("", `### 今日复习（${reviewCount}）`, "");
    lines.push(reviews.slice(0, 12).map((w) => w.word).join(" · ") + (reviewCount > 12 ? " …" : ""));
  }

  lines.push(
    "",
    `[开始今日学习 →](${base}archive/${payload.date}.html)`,
    "",
    "每天 08:00 自动推送 · 词根记忆法"
  );
  return lines.join("\n");
}

export default {
  async scheduled(event, env, ctx) {
    const date = shanghaiDate();
    const base = trimBase(env.SITE_URL);
    const dataUrl = `${base}data/${date}.json`;

    const response = await fetch(dataUrl, { cf: { cacheTtl: 0 } });
    if (!response.ok) {
      throw new Error(`Cannot load ${dataUrl}: ${response.status}`);
    }
    const payload = await response.json();
    const title = `${payload.date_cn} · 晨间十词`;
    const desp = buildMarkdown(payload, base);

    const push = await fetch(`https://sctapi.ftqq.com/${env.SERVERCHAN_SENDKEY}.send`, {
      method: "POST",
      headers: { "Content-Type": "application/json;charset=utf-8" },
      body: JSON.stringify({ title, desp }),
    });
    const result = await push.json();
    if (result.code !== 0) {
      throw new Error(`Server酱 error: ${JSON.stringify(result)}`);
    }
    console.log(`Sent ${date}: ${result.message || "ok"}`);
  },

  async fetch(request, env) {
    return new Response("Morning Words push worker is running.\n", {
      headers: { "Content-Type": "text/plain; charset=utf-8" },
    });
  },
};
