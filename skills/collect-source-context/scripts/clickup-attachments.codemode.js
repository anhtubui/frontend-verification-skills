// Download every attachment of a list of ClickUp tasks in one `codemode` call.
//
// The signed URLs go straight from the MCP tool to save_attachments.py. They
// never reach the model, so nothing has to be copied by hand. PiG still logs
// nested calls in its local session file, so the expired URLs do end up there.
//
// Set `ids` and `outDir` before this code runs. SKILL.md shows the loader.
const script = "~/.agents/skills/collect-source-context/scripts/save_attachments.py";
const quote = (s) => `'${String(s).replace(/'/g, `'\\''`)}'`;
const data = (r) => {
  if (r.isError) throw new Error("ClickUp returned an error");
  return r.structuredContent ?? JSON.parse(r.content?.[0]?.text ?? "{}");
};

const lines = [];
for (const id of ids) {
  let task;
  try {
    const result = data(await tools.mcp__clickup__clickup_get_task({
      task_id: id, include: ["description", "attachments"],
    }));
    task = result.task ?? result;
  } catch (error) {
    text(`FAIL ${id} could not read the task`);
    continue;
  }

  const attachments = task.attachments ?? [];
  // Screen recordings are often links in the description, not attachments.
  // A `sharing.clickup.com/clip` link opens a web page, but the same
  // workspace and file id also work on the attachment host.
  const clips = new Map();
  const link = /\/(t\d+)\/([0-9a-f-]{36})\/\2\.(webm|mp4|mov)/g;
  for (const [, workspace, id, ext] of JSON.stringify(task).matchAll(link)) {
    if (attachments.some((a) => String(a.id).startsWith(id))) continue;
    clips.set(id, { ext, url: `https://${workspace}.p.clickup-attachments.com/${workspace}/${id}/${id}.${ext}` });
  }
  text(`${id} attachments=${attachments.length} clips=${clips.size}`);

  // `n` keeps the ticket's order. The id prefix lets you match a file to the ticket text.
  let n = 0;
  for (const a of attachments) {
    n += 1;
    const ext = (String(a.id).match(/\.(\w+)$/) ?? String(a.title ?? "").match(/\.(\w+)$/))?.[1] ?? "bin";
    const name = `${id}-${n}-${String(a.id).slice(0, 8)}.${ext}`;
    try {
      const d = data(await tools.mcp__clickup__clickup_download_task_attachment({
        task_id: id, attachment_id: a.id,
      }));
      const url = d.url ?? d.download_url;
      if (url) lines.push(`${name}\t${url}`);
      else text(`FAIL ${name} no download URL`);
    } catch (error) {
      text(`FAIL ${name} could not get a download URL`);
    }
  }
  for (const [clipId, clip] of clips) {
    n += 1;
    lines.push(`${id}-${n}-${clipId.slice(0, 8)}.${clip.ext}\t${clip.url}`);
  }
}

if (lines.length) {
  const result = await tools.bash({
    command: `printf '%s\\n' ${lines.map(quote).join(" ")} | python3 ${script} ${quote(outDir)}`,
    timeout: 300,
  });
  text(result.output);
  if (result.exit_code !== 0) text(`exit_code=${result.exit_code}`);
} else {
  text("nothing to download");
}
