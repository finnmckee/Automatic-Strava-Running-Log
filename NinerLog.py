from flask import Flask, render_template
import requests
import urllib3
from datetime import date as dt_date, datetime, timedelta

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

NinerLog = Flask(__name__)

def get_strava_data():
    auth_url = "https://www.strava.com/oauth/token"
    activities_url = "https://www.strava.com/api/v3/athlete/activities"

    payload = {
        'client_id': "126979",
        'client_secret': 'f4c8217c448f4d8087f53b96407b9d5cbaf4de54',
        'refresh_token': '3df172944c8f37c945b8e291d7bd3ec2c3d3dce2',
        'grant_type': 'refresh_token',
        'f': 'json'
    }

    res = requests.post(auth_url, data=payload, verify=False)
    access_token = res.json()['access_token']

    header = {'Authorization': 'Bearer ' + access_token}
    param = {'per_page': 200, 'page': 1}
    my_dataset = requests.get(activities_url, headers=header, params=param).json()
    today = dt_date.today()
    iso_year, iso_week, iso_weekday = today.isocalendar()
    today = datetime.today()
    start_of_week = today - timedelta(days=iso_weekday - 1)
    current_week_dates = []
    current_activities = []
    activity_dates_list = []
    missing_dates = []
    xt_dates = []
    full_xt = []
    final_output = ""

    for i in range(7):
        current_date = start_of_week + timedelta(days=i)
        current_week_dates.append(current_date.strftime("%Y-%m-%d"))

    for activity in my_dataset:
        activity_date = activity['start_date_local'][0:10]
        if activity_date in current_week_dates:
            current_activities.append(activity)

    start_of_week = str(start_of_week)[0:10]
    current_activities.reverse()
    week_day_list = ["MONDAY: ", "TUESDAY: ", "WEDNESDAY: ", "THURSDAY: ", "FRIDAY: ", "SATURDAY: ", "SUNDAY: "]
    final_output += f"\nRunning Log Week of {start_of_week} Finn McKee\n\n"
    mileage = 0
    XT_min = 0

    for activity in current_activities:
        pace = (1 / ((activity["average_speed"]) / 1609 * 60))
        seconds = pace % 1
        if round(seconds * 60) == 60:
            pace += 1
            seconds = "00"
        elif round(seconds * 60) < 10:
            seconds = "0" + str(round((seconds * 60)))
        else:
            seconds = str(round((seconds * 60)))
        true_pace = str(int(pace)) + ":" + seconds
        seconds = activity['moving_time']
        minutes = seconds // 60
        hours = minutes // 60
        leftover_seconds = seconds % 60
        xt_time = round(seconds / 60)
        if len(str(leftover_seconds)) < 2:
            leftover_seconds = '0' + str(leftover_seconds)
        if minutes // 60 >= 1:
            minutes = minutes - hours * 60
        if len(str(minutes)) < 2:
            minutes = '0' + str(minutes)
        time = str(hours) + ':' + str(minutes) + ':' + str(leftover_seconds)
        activity_date = activity['start_date_local'][0:10]

        activity_dates_list.append(activity_date)

        if activity['has_heartrate'] == True:
            avg_heartrate = str(activity['average_heartrate'])
        else:
            avg_heartrate = "N/A"

        if activity_date in current_week_dates:
            final_output += (week_day_list[(current_week_dates.index(activity_date))])
            if activity['workout_type'] == 3:
                mileage += (round((activity["distance"]) / 1609))
                final_output += ("Workout: " + "\nWorkout Splits:\n" + (str(round(
                    (activity["distance"]) / 1609))) + " Total miles " + "\nRecovery Activities: Rolling, Stretching\n\n")
            elif activity['workout_type'] == 1:
                mileage += (round((activity["distance"]) / 1609))
                final_output += ("Race Info:\nRecovery Activities: Rolling, Stretching\n\n" + (
                    str(round((activity["distance"]) / 1609))) + " Total miles\n\n")
            elif activity['sport_type'] != 'Run':
                XT_min += xt_time
                xt_dates.append(activity_date)
                final_output += (activity[
                                     'sport_type'] + " XT\nTotal Time: " + time + "\nAverage Heartrate: " + avg_heartrate + " bpm\n\n")
            else:
                mileage += (round((activity["distance"]) / 1609))
                final_output += ((str(round((activity[
                    "distance"]) / 1609))) + " miles @ " + true_pace + " pace\nTotal Time: " + time + "\nAverage Heartrate: " + avg_heartrate + " bpm\nSpeed Development:\nRecovery Activities: Rolling, Stretching\n\n")

    for date in current_week_dates:
        if date not in activity_dates_list:
            missing_dates.append(date)

    for date in xt_dates:
        if current_week_dates.count(date) == 1:
            full_xt.append(date)
    if len(missing_dates) > 0:
        recent_day_off = missing_dates[-1]
    else:
        recent_day_off = ""

    if len(full_xt) > 0:
        recent_xt_day = full_xt[-1]
    else:
        recent_xt_day = ""

    final_output += ("Week Totals: " + str(mileage) + " miles and " + str(
        XT_min) + " XT minutes" + "\nLast day off running: " + recent_xt_day + "\nLast day fully off: " + recent_day_off + "\nThoughts on week:\nGoal for next week:")

    return final_output

@NinerLog.route('/')
def home():
    data = get_strava_data()
    return render_template('index.html', data=data)

if __name__ == '__main__':
    NinerLog.run(debug=True)
