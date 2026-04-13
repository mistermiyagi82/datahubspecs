const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * POST a file for validation
 * @param {File} file - The file to validate
 * @param {Function} onProgress - Progress callback (0-100)
 * @returns {Promise<Object>} - Validation report
 */
export async function validateFile(file, onProgress = null) {
  const formData = new FormData();
  formData.append('file', file);

  const url = `${API_BASE_URL}/validate`;
  console.log('Uploading file to:', url);
  console.log('File:', file.name, 'Size:', file.size, 'Type:', file.type);

  try {
    const xhr = new XMLHttpRequest();

    if (onProgress) {
      xhr.upload.addEventListener('progress', (e) => {
        if (e.lengthComputable) {
          const percentComplete = (e.loaded / e.total) * 100;
          onProgress(percentComplete);
        }
      });
    }

    return new Promise((resolve, reject) => {
      xhr.addEventListener('load', () => {
        console.log('Response received:', xhr.status, xhr.statusText);
        if (xhr.status === 200) {
          try {
            const data = JSON.parse(xhr.responseText);
            console.log('Validation successful');
            resolve(data);
          } catch (e) {
            console.error('Failed to parse response:', e);
            reject(new Error(`Failed to parse response: ${e.message}`));
          }
        } else {
          console.error('Server error:', xhr.status, xhr.responseText);
          reject(new Error(`Server error: ${xhr.status} ${xhr.statusText}`));
        }
      });

      xhr.addEventListener('error', (e) => {
        console.error('Network error:', e);
        reject(new Error(`Network error: Could not reach validation server at ${url}`));
      });

      xhr.addEventListener('abort', () => {
        console.warn('Upload cancelled');
        reject(new Error('Upload cancelled'));
      });

      xhr.addEventListener('timeout', () => {
        console.error('Request timeout');
        reject(new Error('Request timeout - file may be too large'));
      });

      xhr.timeout = 300000; // 5 minute timeout for large files
      xhr.open('POST', url, true);
      xhr.send(formData);
    });
  } catch (error) {
    console.error('Validation error:', error);
    throw error;
  }
}

/**
 * Tag a file with a schema
 * @param {string} fileHash - Hash of the validated file
 * @param {string} schemaName - Name of the schema
 * @param {string} description - Optional description
 * @returns {Promise<Object>} - Response from server
 */
export async function tagSchema(fileHash, schemaName, description = '') {
  try {
    const response = await fetch(`${API_BASE_URL}/schema/tag`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        file_hash: fileHash,
        schema_name: schemaName,
        description: description,
      }),
    });

    if (!response.ok) {
      throw new Error(`Server error: ${response.status} ${response.statusText}`);
    }

    return await response.json();
  } catch (error) {
    throw error;
  }
}

/**
 * Get schema details
 * @param {string} schemaName - Name of the schema
 * @returns {Promise<Object>} - Schema definition
 */
export async function getSchema(schemaName) {
  try {
    const response = await fetch(`${API_BASE_URL}/schema/${encodeURIComponent(schemaName)}`);

    if (!response.ok) {
      throw new Error(`Server error: ${response.status} ${response.statusText}`);
    }

    return await response.json();
  } catch (error) {
    throw error;
  }
}

/**
 * Get list of available schemas
 * @returns {Promise<Array>} - List of schema names
 */
export async function listSchemas() {
  try {
    const response = await fetch(`${API_BASE_URL}/schemas`);

    if (!response.ok) {
      throw new Error(`Server error: ${response.status} ${response.statusText}`);
    }

    return await response.json();
  } catch (error) {
    throw error;
  }
}

/**
 * Download validation report as JSON
 * @param {Object} report - The validation report
 * @param {string} fileName - File name for download
 */
export function downloadReport(report, fileName = 'validation-report.json') {
  const element = document.createElement('a');
  element.setAttribute(
    'href',
    'data:text/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(report, null, 2))
  );
  element.setAttribute('download', fileName);
  element.style.display = 'none';
  document.body.appendChild(element);
  element.click();
  document.body.removeChild(element);
}
