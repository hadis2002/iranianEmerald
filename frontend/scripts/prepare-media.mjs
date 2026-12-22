import { mkdir, readdir, stat } from "node:fs/promises"
import { dirname, join, relative } from "node:path"
import sharp from "sharp"

// Produce web-sized derivatives at build time. Keep the originals and URLs intact.
const source = "public/images"
const output = "public/media"
for (const item of await readdir(source, { recursive: true, withFileTypes: true })) {
  if (!item.isFile() || !/\.(jpe?g|png)$/i.test(item.name)) continue
  const path = join(item.parentPath, item.name)
  const base = join(output, relative(source, path))
  await mkdir(dirname(base), {recursive:true})
  const width = /ingredients|packaging/.test(path) ? 700 : 1440
  const variants=[["",width],[".thumb",240],...(/product/.test(path)?[[".mobile",640],[".medium",960]]:/ingredients/.test(path)?[[".medium",480]]:[])]
  for (const [suffix, size] of variants) {
    const target = base + suffix + ".webp"
    const existing = await stat(target).catch(() => null)
    if (existing && existing.mtimeMs > (await stat(path)).mtimeMs) continue
    await sharp(path, { failOn:"error" }).rotate().resize({width:size,withoutEnlargement:true})
      .webp({quality:suffix ? 78 : 85}).toFile(target)
  }
}
