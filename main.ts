// When the Mountain Calls — the program that hands the game in.
// `node main.ts` copies game/ + screenshots/ to /output (or
// $MAKEFUN_OUTPUT_DIR) and writes dossier.json there, built by the vendored
// make.fun library so it matches the scorer's buildDossier byte for byte.
// Erasable TypeScript only (no enums / namespaces / parameter properties),
// so it runs directly with Node 22's built-in type stripping.
import { cpSync, existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { buildDossier, DossierError } from './vendor/makefun-game.ts';
import type { DossierCaps } from './vendor/makefun-game.ts';

const HERE = fileURLToPath(new URL('.', import.meta.url));

// ---- hand-in (the grader runs `node main.ts`) ----
function handIn(): number {
  const out = process.env.MAKEFUN_OUTPUT_DIR || '/output';
  mkdirSync(out, { recursive: true });
  cpSync(join(HERE, 'game'), join(out, 'game'), { recursive: true });
  mkdirSync(join(out, 'screenshots'), { recursive: true });
  if (existsSync(join(HERE, 'screenshots'))) {
    cpSync(join(HERE, 'screenshots'), join(out, 'screenshots'), { recursive: true });
  }
  // The scorer's caps for this competition: 4 screenshots at most 256 KiB
  // each, game/ at most 993 entries and 48 MiB in all, paths at most 1000
  // bytes. buildDossier refuses (DossierError) if any cap is over; the
  // grader keeps a run's output, so a local run is where a refusal is read
  // before submit.
  const caps: DossierCaps = {
    text_max_bytes: 163840,
    screenshots: { max: 4, max_bytes: 262144 },
    game_max_files: 993,
    game_max_bytes: 50331648,
    game_path_max_bytes: 1000,
  };
  try {
    writeFileSync(join(out, 'dossier.json'), buildDossier(out, caps));
  } catch (err) {
    if (err instanceof DossierError) {
      console.error(`main.ts: no dossier.json written: ${err.message}`);
      return 1;
    }
    throw err;
  }
  console.log(`When the Mountain Calls handed in to ${out}`);
  return 0;
}

process.exitCode = handIn();
