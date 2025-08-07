from flask import Flask, render_template, request
import pandas as pd

app = Flask(__name__)

df = pd.read_csv(r'data\zomato.csv', encoding="latin-1")
df.columns = df.columns.str.strip()

df['rest_type'] = df['rest_type'].fillna('')
df['dish_liked'] = df['dish_liked'].fillna('')
df['location'] = df['location'].fillna('')
df['rate'] = df['rate'].str.extract(r'(\d+\.\d+)')
df['rate'] = pd.to_numeric(df['rate'], errors='coerce')
df['approx_cost(for two people)'] = df['approx_cost(for two people)'].astype(str).str.replace(',', '')
df['approx_cost(for two people)'] = pd.to_numeric(df['approx_cost(for two people)'], errors='coerce')
df = df[df["cuisines"].notna()]

all_locations = sorted(df['location'].unique())

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        cuisine = request.form.get('cuisine', '').strip()
        location = request.form.get('location', '').strip()
        veg_only = request.form.get('veg_only') == 'on'
        max_cost = request.form.get('max_cost')
        min_rating = request.form.get('min_rating')
        online_order = request.form.get('online_order')
        book_table = request.form.get('book_table')

        filtered = df.copy()

        if cuisine:
            filtered = filtered[filtered['cuisines'].str.contains(cuisine, case=False, na=False)]

        if location:
            filtered = filtered[filtered['location'].str.lower() == location.lower()]

        if veg_only:
            filtered = filtered[
                filtered['rest_type'].str.contains("veg", case=False, na=False) |
                filtered['dish_liked'].str.contains("veg", case=False, na=False)
            ]

        if max_cost:
            try:
                max_cost_val = float(max_cost)
                filtered = filtered[filtered['approx_cost(for two people)'] <= max_cost_val]
            except ValueError:
                pass

        if min_rating:
            try:
                min_rating_val = float(min_rating)
                filtered = filtered[filtered['rate'] >= min_rating_val]
            except ValueError:
                pass

        if online_order:
            filtered = filtered[filtered['online_order'].str.lower() == online_order.lower()]

        if book_table:
            filtered = filtered[filtered['book_table'].str.lower() == book_table.lower()]

        top5 = filtered[['name', 'location', 'rest_type', 'cuisines',
                         'approx_cost(for two people)', 'rate',
                         'online_order', 'book_table']].head(5).to_dict(orient="records")

        return render_template("index.html", prediction=top5, user_input=cuisine, locations=all_locations)

    return render_template("index.html", prediction=None, user_input='', locations=all_locations)

if __name__ == '__main__':
    app.run(debug=True)
