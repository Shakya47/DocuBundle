import fs from 'fs';
import path from 'path';

// This script generates a JSON file for the frontend by reading the config and PDF files.
const configPath = path.resolve('../config/docs-config.json');
const pdfDir = path.resolve('../');
const outputPath = path.resolve('./src/data/docs.json');

const rawConfig = JSON.parse(fs.readFileSync(configPath, 'utf8'));

// Get all PDF files in the root
const files = fs.readdirSync(pdfDir);
const pdfFiles = files.filter(f => f.endsWith('.pdf'));

const docsData = Object.entries(rawConfig).map(([key, config]) => {
  // Find matching PDF file if exists
  // The Python script names them like: {Project}_Docs_v{version}_{date}.pdf
  const matchingPdf = pdfFiles.find(pdf => pdf.toLowerCase().includes(config.name.toLowerCase().replace(/\s+/g, '_')));
  
  return {
    id: key,
    name: config.name,
    description: config.name + " Documentation",
    pdfUrl: matchingPdf ? `/${matchingPdf}` : null,
    repoUrl: config.repo_url,
    onlineUrl: config.online_docs_url
  };
}).filter(doc => doc.pdfUrl !== null); // Only show docs that have an exported PDF

// Ensure data directory exists
const dataDir = path.dirname(outputPath);
if (!fs.existsSync(dataDir)) {
  fs.mkdirSync(dataDir, { recursive: true });
}

fs.writeFileSync(outputPath, JSON.stringify(docsData, null, 2));
console.log(`Generated ${docsData.length} document entries in ${outputPath}`);
