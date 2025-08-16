import { useState } from 'react';
import './App.css';

function App() {
  const [file, setFile] = useState(null);
  const [resumeSections, setResumeSections] = useState({});
  const [analysis, setAnalysis] = useState(null);

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleUpload = async () => {
    if (!file) {
      alert('Please select a file first!');
      return;
    }

    const formData = new FormData();
    formData.append('resume', file);

    try {
      const response = await fetch('http://127.0.0.1:5000/upload', {
        method: 'POST',
        body: formData,
      });

      if (response.ok) {
        const data = await response.json();
        setResumeSections(data.sections);
        setAnalysis(data.analysis);
        alert('File uploaded and analyzed successfully!');
      } else {
        alert('File upload failed.');
      }
    } catch (error) {
      console.error('Error uploading file:', error);
      alert('An error occurred while uploading the file.');
    }
  };

  const handleSectionChange = (sectionName, value) => {
    setResumeSections(prevSections => ({
      ...prevSections,
      [sectionName]: value.split('\n')
    }));
  };

  const handleDownload = async () => {
    // Reconstruct the text from sections
    let fullText = "";
    for (const section in resumeSections) {
        fullText += section.toUpperCase() + "\n";
        fullText += resumeSections[section].join("\n") + "\n\n";
    }

    try {
      const response = await fetch('http://127.0.0.1:5000/download', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text: fullText }),
      });

      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'resume.docx';
        document.body.appendChild(a);
        a.click();
        a.remove();
      } else {
        alert('Download failed.');
      }
    } catch (error) {
      console.error('Error downloading file:', error);
      alert('An error occurred while downloading the file.');
    }
  };

  return (
    <div className="App">
      <h1>Resume Builder</h1>
      <input type="file" onChange={handleFileChange} accept=".docx" />
      <button onClick={handleUpload}>Upload & Analyze</button>

      {analysis && (
        <div className="analysis">
          <h2>Analysis</h2>
          {analysis.experience_analysis && (
            <div>
              <h3>Experience Section</h3>
              <p>Action Verbs Found: {analysis.experience_analysis.action_verbs_found}</p>
              <p>Quantifiable Achievements: {analysis.experience_analysis.quantifiable_achievements}</p>
              <ul>
                {analysis.experience_analysis.suggestions.map((suggestion, index) => (
                  <li key={index}>{suggestion}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      <div className="resume-editor">
        <h2>Edit Resume</h2>
        {Object.entries(resumeSections).map(([sectionName, content]) => (
          <div key={sectionName} className="resume-section">
            <h3>{sectionName.toUpperCase()}</h3>
            <textarea
              value={content.join('\n')}
              onChange={(e) => handleSectionChange(sectionName, e.target.value)}
              rows="10"
              cols="100"
            />
          </div>
        ))}
        {Object.keys(resumeSections).length > 0 && (
            <button onClick={handleDownload}>Download as .docx</button>
        )}
      </div>
    </div>
  );
}

export default App;
