#!/usr/bin/env node

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Read the jobs.ts file
const jobsPath = path.join(__dirname, 'data', 'jobs.ts');
const jobsContent = fs.readFileSync(jobsPath, 'utf8');

// Extract the jobs array from the TypeScript file
const matches = jobsContent.match(/export const jobs: Job\[\] = \[([\s\S]*)\]/);
if (!matches) {
    console.error('Could not find jobs array in jobs.ts');
    process.exit(1);
}

const jobsArrayContent = matches[1];

// Parse jobs by finding complete job objects
function parseJobs(content) {
    const jobs = [];
    const lines = content.split('\n');
    let currentJob = null;
    let braceCount = 0;
    let inJob = false;
    
    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();
        
        if (line.includes('id:') && (line.includes('{') || lines[i-1]?.includes('{'))) {
            inJob = true;
            currentJob = {
                lineStart: i + 1,
                content: line,
                properties: {}
            };
            
            // Extract ID
            const idMatch = line.match(/id:\s*(\d+)/);
            if (idMatch) {
                currentJob.id = parseInt(idMatch[1]);
            }
        }
        
        if (inJob) {
            currentJob.content += '\n' + line;
            
            // Count braces to detect end of job object
            braceCount += (line.match(/\{/g) || []).length;
            braceCount -= (line.match(/\}/g) || []).length;
            
            // Extract properties
            if (line.includes('title:')) {
                const titleMatch = line.match(/title:\s*"([^"]+)"/);
                if (titleMatch) currentJob.properties.title = titleMatch[1];
            }
            
            if (line.includes('pitch:')) {
                const pitchMatch = line.match(/pitch:\s*"([^"]*)/);
                if (pitchMatch) currentJob.properties.pitch = pitchMatch[1];
            }
            
            if (line.includes('keyUse:')) {
                const keyUseMatch = line.match(/keyUse:\s*"([^"]*)/);
                if (keyUseMatch) currentJob.properties.keyUse = keyUseMatch[1];
            }
            
            if (line.includes('prompts:')) {
                const promptsMatch = line.match(/prompts:\s*"([^"]*)/);
                if (promptsMatch) currentJob.properties.prompts = promptsMatch[1];
            }
            
            if (line.includes('automation:')) {
                const automationMatch = line.match(/automation:\s*"([^"]*)/);
                if (automationMatch) currentJob.properties.automation = automationMatch[1];
            }
            
            if (line.includes('kpi:')) {
                const kpiMatch = line.match(/kpi:\s*"([^"]*)/);
                if (kpiMatch) currentJob.properties.kpi = kpiMatch[1];
            }
            
            if (braceCount <= 0 && line.includes('}')) {
                inJob = false;
                currentJob.lineEnd = i + 1;
                jobs.push(currentJob);
                currentJob = null;
                braceCount = 0;
            }
        }
    }
    
    return jobs;
}

const jobs = parseJobs(jobsArrayContent);

console.log('=== JOBS.TS VALIDATION REPORT ===\n');
console.log(`Total jobs found: ${jobs.length}\n`);

// Check for duplicate IDs
const idCount = {};
const duplicateIds = [];
jobs.forEach(job => {
    if (job.id) {
        idCount[job.id] = (idCount[job.id] || 0) + 1;
        if (idCount[job.id] > 1) {
            duplicateIds.push(job.id);
        }
    }
});

if (duplicateIds.length > 0) {
    console.log('🔴 DUPLICATE IDs FOUND:');
    duplicateIds.forEach(id => {
        console.log(`  - ID ${id} appears ${idCount[id]} times`);
    });
    console.log('');
} else {
    console.log('✅ No duplicate IDs found\n');
}

// Check for missing properties
const requiredProperties = ['title', 'pitch', 'keyUse', 'prompts', 'automation', 'kpi'];
const incompleteJobs = [];

jobs.forEach(job => {
    const missing = [];
    requiredProperties.forEach(prop => {
        if (!job.properties[prop] || job.properties[prop].trim() === '') {
            missing.push(prop);
        }
    });
    
    if (missing.length > 0 || !job.id) {
        incompleteJobs.push({
            id: job.id || 'MISSING_ID',
            lineStart: job.lineStart,
            lineEnd: job.lineEnd,
            missing: missing,
            hasId: !!job.id
        });
    }
});

if (incompleteJobs.length > 0) {
    console.log('🔴 INCOMPLETE JOBS FOUND:');
    incompleteJobs.forEach(job => {
        console.log(`  - Job ID ${job.id} (lines ${job.lineStart}-${job.lineEnd || 'unknown'})`);
        if (!job.hasId) console.log(`    ❌ Missing ID`);
        if (job.missing.length > 0) {
            console.log(`    ❌ Missing properties: ${job.missing.join(', ')}`);
        }
    });
    console.log('');
} else {
    console.log('✅ All jobs have required properties\n');
}

// Check for truncated content
const truncatedJobs = [];
jobs.forEach(job => {
    Object.entries(job.properties).forEach(([prop, value]) => {
        if (value && (
            value.includes('...') || 
            value.endsWith('را') || 
            value.endsWith('برای') || 
            value.endsWith('که') ||
            value.length < 10
        )) {
            truncatedJobs.push({
                id: job.id,
                property: prop,
                value: value.substring(0, 50) + '...',
                lineStart: job.lineStart
            });
        }
    });
});

if (truncatedJobs.length > 0) {
    console.log('🔴 POTENTIALLY TRUNCATED CONTENT:');
    truncatedJobs.forEach(job => {
        console.log(`  - Job ID ${job.id} (line ${job.lineStart}): ${job.property} = "${job.value}"`);
    });
    console.log('');
} else {
    console.log('✅ No obviously truncated content found\n');
}

// Check for special characters
const specialCharJobs = [];
jobs.forEach(job => {
    Object.entries(job.properties).forEach(([prop, value]) => {
        if (value && (/[\f\r\u0000-\u001F]/.test(value) || value.includes('\f'))) {
            specialCharJobs.push({
                id: job.id,
                property: prop,
                lineStart: job.lineStart
            });
        }
    });
});

if (specialCharJobs.length > 0) {
    console.log('🔴 JOBS WITH SPECIAL CHARACTERS:');
    specialCharJobs.forEach(job => {
        console.log(`  - Job ID ${job.id} (line ${job.lineStart}): ${job.property} contains special characters`);
    });
    console.log('');
} else {
    console.log('✅ No problematic special characters found\n');
}

// Summary
console.log('=== SUMMARY ===');
console.log(`Total issues found: ${duplicateIds.length + incompleteJobs.length + truncatedJobs.length + specialCharJobs.length}`);
console.log(`- Duplicate IDs: ${duplicateIds.length}`);
console.log(`- Incomplete jobs: ${incompleteJobs.length}`);
console.log(`- Potentially truncated content: ${truncatedJobs.length}`);
console.log(`- Special character issues: ${specialCharJobs.length}`);

// Export results for other scripts to use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        jobs,
        duplicateIds,
        incompleteJobs,
        truncatedJobs,
        specialCharJobs,
        totalIssues: duplicateIds.length + incompleteJobs.length + truncatedJobs.length + specialCharJobs.length
    };
}
