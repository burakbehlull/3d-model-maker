#!/usr/bin/env node
/**
 * Check frontend file structure
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

function checkStructure() {
    console.log('Checking frontend structure...\n');
    
    const requiredFiles = [
        'package.json',
        'tsconfig.json',
        'vite.config.ts',
        'index.html',
        'src/main.tsx',
        'src/App.tsx',
        'src/index.css',
        'src/components/JobPanel.tsx',
        'src/components/SettingsPanel.tsx',
        'src/components/Sidebar.tsx',
        'src/components/HardwarePanel.tsx',
        'src/components/ViewportCanvas.tsx',
        'src/hooks/useIsTauri.ts',
        'src/lib/api.ts',
        'src/types/index.ts',
    ];
    
    let missing = [];
    let present = [];
    
    for (const file of requiredFiles) {
        const fullPath = path.join(__dirname, file);
        if (fs.existsSync(fullPath)) {
            present.push(file);
            console.log(`✅ ${file}`);
        } else {
            missing.push(file);
            console.log(`❌ ${file} - MISSING`);
        }
    }
    
    console.log(`\n${'='.repeat(60)}`);
    console.log(`Present: ${present.length}/${requiredFiles.length}`);
    console.log(`Missing: ${missing.length}/${requiredFiles.length}`);
    
    if (missing.length > 0) {
        console.log(`\n❌ Missing files:`);
        for (const f of missing) {
            console.log(`   - ${f}`);
        }
        return false;
    } else {
        console.log(`\n✅✅✅ ALL FILES PRESENT ✅✅✅`);
        return true;
    }
}

const success = checkStructure();
process.exit(success ? 0 : 1);
