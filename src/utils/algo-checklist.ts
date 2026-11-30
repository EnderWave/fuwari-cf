import MarkdownIt from "markdown-it";
import katex from "katex";

export const levels = [
	{ id: "blue", label: "蓝及以下", source: "🟦 蓝及以下" },
	{ id: "purple", label: "紫", source: "🟪 紫" },
	{ id: "black", label: "黑 · NOI", source: "⬛ 黑·NOI" },
	{ id: "noi-plus", label: "黑 · NOI+/CTSC", source: "⬛+ 黑·NOI+/CTSC" },
] as const;

const md = new MarkdownIt();
// Consume the TeX before Markdown interprets underscores, backslashes or stars.
md.inline.ruler.before("escape", "tex", (state, silent) => {
	if (state.src[state.pos] !== "$") return false;
	const delimiter = state.src.startsWith("$$", state.pos) ? "$$" : "$";
	const start = state.pos + delimiter.length;
	let end = state.src.indexOf(delimiter, start);
	while (end !== -1 && state.src[end - 1] === "\\") {
		end = state.src.indexOf(delimiter, end + delimiter.length);
	}
	if (end <= start) return false;
	if (!silent) {
		const token = state.push("tex", "", 0);
		token.content = state.src.slice(start, end);
		token.markup = delimiter;
	}
	state.pos = end + delimiter.length;
	return true;
});
md.renderer.rules.tex = (tokens, index) => katex.renderToString(tokens[index].content, {
	displayMode: tokens[index].markup === "$$",
	throwOnError: false,
});

function render(source: string) {
	// The Obsidian document has blank lines between table rows and NBSP indentation.
	return md.render(source.replace(/\u00a0/g, " ")
		.replace(/^ +(?=\$\$)/gm, "")
		.replace(/\|[ \t]*\n(?:[ \t]*\n)+(?=\|)/g, "|\n")
		.replaceAll(levels[3].source, levels[3].label));
}

export function sectionNumber(title: string) {
	return /^(\d+\.\d+)\s/.exec(title)?.[1];
}

function readSection(text: string, id: string) {
	const [heading, ...lines] = text.trim().split("\n");
	const title = heading.replace(/\s*`\[.*?\]`\s*$/, "").trim();
	const [intro, ...entries] = lines.join("\n").replace(/^---\s*$/gm, "").split(/(?=^- \[[ xX]\] )/m);
	const items = entries.map(line => {
		const checked = /^- \[x\]/i.test(line);
		const entry = line.slice(6);
		const match = /^`\[([^\]]+)\]`\s*/.exec(entry);
		const level = levels.find(level => level.source === match?.[1] || level.label === match?.[1]);
		if (!level || !match) throw new Error(`无法识别“${title}”中的优先级：${entry.slice(0, 60)}`);
		return { level, checked, html: render(entry.slice(match[0].length)) };
	});
	return { id, title, intro: render(intro), items };
}

export function readChecklist(source: string) {
	const body = source.replace(/\r\n/g, "\n").replace(/^---\n[\s\S]*?\n---\n/, "");
	const [opening, ...chapters] = body.split(/^## /m);
	return {
		intro: render(opening.replace(/^# .*$/m, "").replace(/^---\s*$/gm, "")),
		chapters: chapters.filter(text => text.split("\n")[0].trim() !== "目录").map((text, index) => {
			const [header, ...sections] = text.split(/^### /m);
			const id = `chapter-${index + 1}`;
			return { ...readSection(header, id), sections: sections.map((section, i) => readSection(section, `${id}-${i + 1}`)) };
		}).filter(chapter => chapter.title !== "总览与赛场策略"),
	};
}
