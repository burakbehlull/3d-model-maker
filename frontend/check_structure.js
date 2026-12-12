#!/usr/bin/env node

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

console.log('Checking frontend structure...\n');

const requiredFiles = [
  'src/main.tsx',
  'src/App.tsx',
  'src/index.css',
  'src/components/Sidebar.tsx',
  'src/components/UploadPanel.tsx',
  'src/components/JobPanel.tsx',
  'src/components/HardwarePanel.tsx',
  'src/components/SettingsPanel.tsx',
  'src/components/ModelViewer.tsx',
  'src/components/ViewportCanvas.tsx',
  'src/hooks/useIsTauri.ts',
  'src/hooks/useTauriCommands.ts',
  'src/lib/api.ts',
  'src/types/index.ts',
  'package.json',
  'tsconfig.json',
  'vite.config.ts',
  'tailwind.config.js',
  'postcss.config.js',
];

let missing = [];
let present = [];

requiredFiles.forEach(file => {
  const fullPath = path.join(__dirname, file);
  if (fs.existsSync(fullPath)) {
    present.push(file);
    console.log(`✅ ${file}`);
  } else {
    missing.push(file);
    console.log(`❌ ${file} - MISSING`);
  }
});

console.log(`\n${'='.repeat(60)}`);
console.log(`Present: ${present.length}/${requiredFiles.length}`);
console.log(`Missing: ${missing.length}/${requiredFiles.length}`);

if (missing.length > 0) {
  console.log(`\n❌ Missing files:`);
  missing.forEach(f => console.log(`   - ${f}`));
  process.exit(1);
} else {
  console.log(`\n✅✅✅ ALL FILES PRESENT ✅✅✅`);
  process.exit(0);
}
