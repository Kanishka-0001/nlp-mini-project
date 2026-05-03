from flask import Flask, request, jsonify, render_template_string
import parser  

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Recipe Parser</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-grad: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
            --glass-bg: rgba(255, 255, 255, 0.05);
            --glass-border: rgba(255, 255, 255, 0.1);
            --primary: #8b5cf6;
            --primary-hover: #a78bfa;
            --text: #f8fafc;
            --text-muted: #94a3b8;
        }
        
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Outfit', sans-serif;
        }

        body {
            background: var(--bg-grad);
            color: var(--text);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 2rem;
        }

        .container {
            width: 100%;
            max-width: 900px;
            margin-top: 2rem;
        }

        header {
            text-align: center;
            margin-bottom: 3rem;
            animation: fadeInDown 0.8s ease;
        }

        h1 {
            font-size: 3rem;
            background: linear-gradient(to right, #a855f7, #ec4899);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        }
        
        p.subtitle {
            color: var(--text-muted);
            font-size: 1.1rem;
        }

        .glass-panel {
            background: var(--glass-bg);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid var(--glass-border);
            border-radius: 20px;
            padding: 2rem;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
            animation: fadeInUp 0.8s ease;
        }

        textarea {
            width: 100%;
            height: 150px;
            background: rgba(0,0,0,0.2);
            border: 1px solid var(--glass-border);
            border-radius: 12px;
            color: var(--text);
            padding: 1.5rem;
            font-size: 1.1rem;
            resize: vertical;
            outline: none;
            transition: border-color 0.3s ease;
            margin-bottom: 1.5rem;
        }

        textarea:focus {
            border-color: var(--primary);
        }

        button {
            background: var(--primary);
            color: white;
            border: none;
            padding: 1rem 2.5rem;
            font-size: 1.1rem;
            font-weight: 600;
            border-radius: 12px;
            cursor: pointer;
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            width: 100%;
        }

        button:hover {
            background: var(--primary-hover);
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(139, 92, 246, 0.4);
        }
        
        button:active {
            transform: translateY(0);
        }

        /* Table Styles */
        .table-container {
            margin-top: 3rem;
            display: none;
            overflow-x: auto;
            animation: fadeIn 0.5s ease;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            text-align: left;
        }

        th, td {
            padding: 1.2rem 1rem;
            border-bottom: 1px solid var(--glass-border);
        }

        th {
            font-weight: 600;
            color: var(--primary-hover);
            text-transform: uppercase;
            font-size: 0.9rem;
            letter-spacing: 1px;
        }

        tr:hover {
            background: rgba(255,255,255,0.02);
        }

        .badge {
            background: rgba(139, 92, 246, 0.2);
            color: #c4b5fd;
            padding: 0.4rem 0.8rem;
            border-radius: 6px;
            font-size: 0.9rem;
            font-weight: 600;
        }

        .loader {
            display: none;
            width: 20px;
            height: 20px;
            border: 3px solid rgba(255,255,255,0.3);
            border-radius: 50%;
            border-top-color: white;
            animation: spin 1s ease-in-out infinite;
        }

        @keyframes spin { to { transform: rotate(360deg); } }
        @keyframes fadeInDown { from { opacity: 0; transform: translateY(-20px); } to { opacity: 1; transform: translateY(0); } }
        @keyframes fadeInUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
        @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
    </style>
</head>
<body>

    <div class="container">
        <header>
            <h1>AI Recipe Parser</h1>
            <p class="subtitle">Powered by spaCy NLP & Regex</p>
        </header>

        <div class="glass-panel">
            <textarea id="ingredientsInput" placeholder="Paste your ingredients here, one per line...&#10;Example:&#10;2 cups finely chopped organic carrots&#10;1 1/2 tbsp olive oil"></textarea>
            <button onclick="parseIngredients()">
                <span id="btnText">Parse Ingredients</span>
                <div class="loader" id="loader"></div>
            </button>
        </div>

        <div class="table-container glass-panel" id="resultsContainer">
            <table id="resultsTable">
                <thead>
                    <tr>
                        <th>Quantity</th>
                        <th>Unit</th>
                        <th>Preparation</th>
                        <th>Item</th>
                    </tr>
                </thead>
                <tbody id="tableBody">
                    <!-- Results will be injected here via JavaScript -->
                </tbody>
            </table>
        </div>
    </div>

    <script>
        async function parseIngredients() {
            const input = document.getElementById('ingredientsInput').value;
            if (!input.trim()) return;

            // Show loading animation
            document.getElementById('btnText').style.display = 'none';
            document.getElementById('loader').style.display = 'block';
            document.getElementById('resultsContainer').style.display = 'none';

            try {
                // Send data to our Python backend
                const response = await fetch('/api/parse', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ ingredients: input })
                });
                
                const data = await response.json();
                
                // Clear old table results
                const tbody = document.getElementById('tableBody');
                tbody.innerHTML = '';
                
                // Populate new table results
                data.results.forEach(row => {
                    const tr = document.createElement('tr');
                    
                    const qty = row.Quantity ? `<span class="badge">${row.Quantity}</span>` : '<span style="color:#64748b">-</span>';
                    const unit = row.Unit || '<span style="color:#64748b">-</span>';
                    const prep = row.Preparation || '<span style="color:#64748b">-</span>';
                    const item = row.Item || '<span style="color:#64748b">-</span>';

                    tr.innerHTML = `
                        <td>${qty}</td>
                        <td>${unit}</td>
                        <td>${prep}</td>
                        <td style="font-weight: 600; color: white;">${item}</td>
                    `;
                    tbody.appendChild(tr);
                });

                // Show the table
                document.getElementById('resultsContainer').style.display = 'block';

            } catch (error) {
                console.error('Error:', error);
                alert("Something went wrong processing the ingredients.");
            } finally {
                // Stop loading animation
                document.getElementById('btnText').style.display = 'block';
                document.getElementById('loader').style.display = 'none';
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    # Serves the gorgeous HTML interface
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/parse', methods=['POST'])
def parse_api():
    # This endpoint receives text from the website, sends it to parser.py, and returns JSON
    data = request.json
    text = data.get('ingredients', '')
    
    # Split by line and filter out empty lines
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    results = []
    for line in lines:
        try:
            # We magically call your parser logic here!
            parsed = parser.parse_ingredient(line)
            results.append(parsed)
        except Exception as e:
            results.append({"Quantity": None, "Unit": None, "Preparation": None, "Item": line})
            
    return jsonify({"results": results})

if __name__ == '__main__':
    print("="*60)
    print("Starting Web Portal on http://127.0.0.1:5000")
    print("Ctrl+Click the link above to open your browser!")
    print("="*60)
    app.run(port=5000)
