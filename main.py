from flask import Flask, render_template, request
from utils.get_courses import get_courses
import requests
import bs4
import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np
import datetime

URL: str = "https://tilstat.github.io/"

app = Flask(__name__)

@app.route("/")
def index():
    courses = get_courses()
    return render_template('index.html', courses=courses)

@app.route("/predict", methods=["POST", "GET"])
def predict():
    selected_slug = request.args.get("course-select")
    if not selected_slug:
        return "Nessun corso selezionato", 400
    selected_course_url = f"{URL}{selected_slug}"
    req = requests.get(selected_course_url)
    html = bs4.BeautifulSoup(req.text, 'html.parser')
    table = html.find("table")
    if not table:
        return f"No table found on {selected_course_url}", 400
    headers: list = []
    for th in table.find_all("th"):
        headers.append(th.text.strip())
    if headers == []:
        return f"No headers found on {selected_course_url}", 400
    years = headers[2:]
    results = []
    table_body = table.find("tbody")
    rows = table_body.find_all('tr')
    if not rows:
        return f"No rows found in table on {selected_course_url}", 400
    for row in rows:
        data_list = row.find_all("td")
        if not data_list:
            return f"No data_list found on {selected_course_url}", 400
        week = data_list[0].text.strip()
        month = data_list[1].text.strip()
        row_data = {
            'periodo': f"{week} {month}",
            'punteggi': {}
        }
        
        for i, year in enumerate(years):
            valore = data_list[i+2].text.strip()
            try:
                row_data['punteggi'][year] = float(valore)
            except ValueError:
                row_data['punteggi'][year] = None
        results.append(row_data)
    
    df = pd.DataFrame(results)
    df_punteggi = df["punteggi"].apply(pd.Series)
    df_completo = pd.concat([df["periodo"], df_punteggi], axis=1).replace(np.nan, 0)
    anni_colonne = df_punteggi.columns.astype('int')
    new_predictions = []
    for row in df_completo.values:
        # -1 è una wild card per dire a numpy di calcolare lui il numero di righe
        # quindi alla fine otterremo un np.array con x righe e 1 colonna
        X = np.array(anni_colonne).reshape(-1,1)
        y = row[1:].astype(float)
        exclude_y_less_0_mask = y > 0
        X_train = X[exclude_y_less_0_mask]
        y_train = y[exclude_y_less_0_mask]
        model = LinearRegression()
        model.fit(X_train,y_train)
        current_year = datetime.datetime.now().year
        pred_new_year_val = model.predict([[current_year]])[0]
        new_predictions.append({
            "period": row[0],
            "pred_val": pred_new_year_val 
        })
    return render_template('predict.html', results=new_predictions)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5001)