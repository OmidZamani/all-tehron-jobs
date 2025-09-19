#!/usr/bin/env node

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Read the jobs.ts file
const jobsPath = path.join(__dirname, 'data', 'jobs.ts');
const jobsContent = fs.readFileSync(jobsPath, 'utf8');

console.log('=== JOBS.TS REPAIR SCRIPT ===\n');

// Function to clean special characters
function cleanText(text) {
    if (!text) return text;
    return text
        .replace(/\f/g, '') // Remove form feed
        .replace(/[\u0000-\u001F]/g, '') // Remove control characters except newlines
        .replace(/\s+/g, ' ') // Normalize whitespace
        .trim();
}

// Function to find and fix duplicate IDs
function fixDuplicateIds(content) {
    console.log('🔧 Fixing duplicate IDs...');
    
    // Find the highest existing ID
    const idMatches = content.match(/id:\s*(\d+)/g) || [];
    let maxId = 0;
    idMatches.forEach(match => {
        const id = parseInt(match.match(/\d+/)[0]);
        if (id > maxId) maxId = id;
    });
    
    // Track IDs we've seen
    const usedIds = new Set();
    let nextId = maxId + 1;
    
    // Replace duplicate IDs
    let fixedContent = content.replace(/id:\s*(\d+)/g, (match, id) => {
        const numId = parseInt(id);
        if (usedIds.has(numId)) {
            console.log(`  - Changing duplicate ID ${numId} to ${nextId}`);
            const result = `id: ${nextId}`;
            usedIds.add(nextId);
            nextId++;
            return result;
        } else {
            usedIds.add(numId);
            return match;
        }
    });
    
    return fixedContent;
}

// Function to clean special characters from properties
function cleanSpecialCharacters(content) {
    console.log('🔧 Cleaning special characters...');
    
    // Clean text inside property values (between quotes)
    let cleanedContent = content.replace(/"([^"]*?)"/g, (match, text) => {
        const cleaned = cleanText(text);
        return `"${cleaned}"`;
    });
    
    return cleanedContent;
}

// Function to fix incomplete job entry (ID 177)
function fixIncompleteJob(content) {
    console.log('🔧 Fixing incomplete job entry (ID 177)...');
    
    // Find the incomplete job and complete it
    const incompleteJobPattern = /{\s*id:\s*177,\s*title:\s*"([^"]*?)",\s*pitch:\s*"([^"]*?)"\s*,?\s*}/g;
    
    const replacement = `{
    id: 177,
    title: "کشک‌فروش محلی",
    pitch: "کشک‌فروش محلی هم می‌تواند از قدرت کلمات برای فروش بیشتر بهره ببرد. این دوره یاد می‌دهد چگونه با ChatGPT فواید و کاربردهای کشک را جذاب برای مشتری توضیح دهید، رسپی‌های جدید با کشک پیشنهاد کنید و به پرسش‌های متداول مشتریان سریع و دقیق جواب دهید.",
    keyUse: "توضیح خواص کشک و نحوه مصرف؛ پیشنهاد چند غذای جدید با کشک؛ آماده کردن پاسخ به سوالات رایج",
    prompts: "خواص کشک محلی و کاربرد آن در غذاهایی مثل آش را مختصر توضیح بده. / سه غذای خلاقانه که با کشک می‌شود تهیه کرد (به‌جز آش) را معرفی کن.",
    automation: "اتصال ChatGPT به WhatsApp برای پاسخ‌دهی خودکار به سوالات رایج مشتری‌ها (مثل طریقه رقیق کردن کشک خشک).",
    kpi: "کاهش سوالات تکراری حضوری؛ افزایش فروش هفتگی کشک با معرفی رسپی‌های جدید",
  }`;
    
    let fixedContent = content.replace(incompleteJobPattern, replacement);
    
    return fixedContent;
}

// Function to fix structural issues
function fixStructuralIssues(content) {
    console.log('🔧 Fixing structural issues...');
    
    // Fix missing commas between job entries
    let fixedContent = content.replace(/}\s*\n\s*{\s*id:/g, '},\n  {\n    id:');
    
    // Ensure proper array closing
    if (!fixedContent.endsWith(']')) {
        fixedContent = fixedContent.trim();
        if (fixedContent.endsWith(',')) {
            fixedContent = fixedContent.slice(0, -1);
        }
        if (!fixedContent.endsWith('}')) {
            fixedContent += '\n  }';
        }
        fixedContent += '\n]';
    }
    
    return fixedContent;
}

// Function to validate and clean the entire file structure
function validateAndClean(content) {
    console.log('🔧 Final validation and cleanup...');
    
    // Ensure proper TypeScript export structure
    const lines = content.split('\n');
    const outputLines = [];
    let inJobsArray = false;
    
    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        
        if (line.includes("import { Job } from '../types';")) {
            outputLines.push(line);
        } else if (line.includes('export const jobs: Job[] = [')) {
            outputLines.push(line);
            inJobsArray = true;
        } else if (inJobsArray) {
            outputLines.push(line);
            if (line.trim() === ']') {
                inJobsArray = false;
            }
        }
    }
    
    return outputLines.join('\n');
}

// Apply all fixes
let repairedContent = jobsContent;

// 1. Fix duplicate IDs
repairedContent = fixDuplicateIds(repairedContent);

// 2. Clean special characters
repairedContent = cleanSpecialCharacters(repairedContent);

// 3. Fix incomplete job
repairedContent = fixIncompleteJob(repairedContent);

// 4. Fix structural issues
repairedContent = fixStructuralIssues(repairedContent);

// 5. Final validation and cleanup
repairedContent = validateAndClean(repairedContent);

// Write the fixed file
const outputPath = path.join(__dirname, 'data', 'jobs.ts.fixed');
fs.writeFileSync(outputPath, repairedContent);

console.log('✅ Repair completed!');
console.log(`Fixed file saved as: ${outputPath}`);
console.log('\nTo apply the fixes, run:');
console.log(`cp "${outputPath}" "${jobsPath}"`);
console.log('\nRe-run validation to verify fixes:');
console.log('node validate-jobs.js');
