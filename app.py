from flask import Flask, render_template, request
import cdsapi
import netCDF4 as nc
from datetime import datetime, timedelta

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        lat = float(request.form["lat"])
        lon = float(request.form["lon"])
        start_date = request.form["start_date"]
        end_date = request.form["end_date"]
        time = request.form["time"]

        area = [lat + 0.125, lon - 0.125, lat - 0.125, lon + 0.125]

        c = cdsapi.Client()
        c.retrieve(
            "reanalysis-era5-single-levels",
            {
                "product_type": "reanalysis",
                "variable": ["2m_temperature"],
                "date": f"{start_date}/{end_date}",
                "time": time,
                "format": "netcdf",
                "area": area,
                "grid": [0.25, 0.25],
            },
            "temp_file.nc",
        )

        dataset = nc.Dataset("temp_file.nc")
        temperature = dataset.variables["t2m"][:]

        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        results = []
        for i in range(len(temperature)):
            current_date = start_dt + timedelta(days=i)
            value = float(temperature[i, 0, 0])
            results.append(
                {"date": current_date.strftime("%Y-%m-%d"), "temperature": value}
            )

        dataset.close()
        return render_template("results.html", lat=lat, lon=lon, results=results)

    return render_template("home.html")


if __name__ == "__main__":
    app.run(debug=True)
