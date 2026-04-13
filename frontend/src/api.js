const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

/**
 * POST a file for validation
 * @param {File} file - The file to validate
 * @param {Function} onProgress - Progress callback (0-100)
 * @returns {Promise<Object>} - Validation report
 */
export async function validateFile(file, onProgress = null) {
  const formData = new FormData();
  formData.append('file', file);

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
        if (xhr.status === 200) {
          const data = JSON.parse(xhr.responseText);
          resolve(data);
        } else {
          reject(new Error(`Server error: ${xhr.status} ${xhr.statusText}`));
        }
      });

      xhr.addEventListener('error', () => {
        reject(new Error('Network error: Could not reach validation server'));
      });

      xhr.addEventListener('abort', () => {
        reject(new Error('Upload cancelled'));
      });

      xhr.open('POST', `${API_BASE_URL}/validate`, true);
      xhr.send(formData);
    });
  } catch (error) {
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
