// Entry untuk bounty gambar: gambar sudah di-render saat build dan
// di-commit sebagai entry.png. Entrypoint ini hanya menyalin file
// tersebut ke direktori output grader, tanpa dependensi eksternal
// (Node stdlib saja) agar run selalu selesai di sandbox.
import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

mkdirSync(outDir, { recursive: true });
copyFileSync(new URL('./entry.png', import.meta.url), join(outDir, 'entry.png'));

