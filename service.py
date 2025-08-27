from datetime import datetime, date
import os
from posixpath import dirname
from random import random
import secrets
import string
from flask import Flask, flash, redirect, request, session, render_template, url_for, jsonify
from functools import wraps
from flaskext.mysql import MySQL
from datetime import date, datetime
from flask_cors import CORS
from flask_mail import Mail, Message
from werkzeug.utils import secure_filename

app = Flask(__name__,)
app.secret_key = '^%&%@JGJHGSA)(HJK!HGJ'

mysql = MySQL()
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'cool'
app.config['MYSQL_DATABASE_DB'] = 'blood_db'
app.config['MYSQL_DATABASE_HOST'] = 'localhost'

# ubuntu path
app.config['UPLOAD_FOLDER'] = 'uploads/'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'webp'}

mysql.init_app(app)
CORS(app)
conn = mysql.connect()


def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def allow_for_loggined_users_only(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login', next=request.endpoint))
        return f(*args, **kwargs)

    return wrapper


def randomString(stringLength):
    """Generate a random string with the combination of lowercase and uppercase letters """
    lettersAndDigits = string.ascii_letters + string.digits
    return ''.join(random.choice(lettersAndDigits) for i in range(stringLength))


# Password Generator

def password(size=8, characters=string.ascii_letters + string.digits):
    return ''.join(random.choice(characters) for _ in range(size))


def create_connection():
    cursor = conn.cursor()
    return cursor


def close_connection(cursor):
    cursor.close()
    return True


@app.route('/')
def index():
    return render_template('login.html')



@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        cursor = create_connection()
        cursor.execute("select id,type from login where username=%s and password=%s",
                       (request.form['username'], request.form['password']))
        row = cursor.fetchone()
        close_connection(cursor)
        if row is None:
            flash('Incorrect username or password supplied')
            return render_template('login.html')
        else:
            session['username'] = request.form['username']
            session['id'] = row[0]
            session['type'] = row[1]


            if row[1] == 'admin':
                return redirect(url_for("new_hospital"))
            if row[1] == 'hospital':
                cursor = create_connection()
                cursor.execute("select id,hospital_name from hospital_registration where login_reference=%s",
                               (row[0]))
                row = cursor.fetchone()
                close_connection(cursor)
                session['hospital_reference']=row[0]
                session['hospital_name']=row[1]
                return redirect(url_for('new_camp'))

            if row[1] == 'camp':
                cursor = create_connection()
                cursor.execute("select id,camp_name from camp where login_reference=%s and camp_date=%s",
                               (row[0],date.today()))
                row = cursor.fetchone()
                if row is None:
                    return redirect(url_for('login'))
                else:
                    session['camp_reference']=row[0]
                    session['camp_name']=row[1]
                close_connection(cursor)
                return redirect(url_for("new_donor"))

    if request.method == 'GET':
        return render_template('login.html')


@app.route('/logout', methods=['GET'])
@allow_for_loggined_users_only
def logout():
    if request.method == 'GET':
        session.clear()
        return redirect(url_for('login'))
    


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------

@app.route('/new_hospital', methods=['GET','POST'])
@allow_for_loggined_users_only
def new_hospital():
    if request.method=='GET':
        return render_template('new_hospital.html')
    elif request.method=='POST':    
        try:
            cursor = create_connection()
            cursor.execute("insert into login (username,password,type,status)values(%s,%s,%s,%s)",(
                request.form['hospital_email'],'password','hospital','accepted'
            ))
            cursor.execute("INSERT INTO `hospital_registration`(`hospital_name`,`hospital_director_name`,`hospital_contact`,`hospital_address`,`hospital_email`,`login_reference`)VALUES(%s,%s,%s,%s,%s,%s)",(
                request.form['hospital_name'],request.form['hospital_director_name'],request.form['hospital_contact'],request.form['hospital_address'],request.form['hospital_email'],cursor.lastrowid
            ))
            conn.commit()
            flash("created successfully")
            return redirect(url_for('new_hospital'))
        except Exception as e:
            flash('Something went wrong !!')
            return redirect(url_for('new_hospital'))



@app.route('/manage_hospital', methods=['GET','POST'])
@allow_for_loggined_users_only
def manage_hospital():
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("SELECT id,hospital_name,hospital_director_name,hospital_contact,hospital_email,hospital_address FROM hospital_registration")
        row = cursor.fetchall()
        close_connection(cursor)
        return render_template('manage_hospital.html',hospitals=row)
    elif request.method=='POST':
        cursor = create_connection()
        cursor.execute("update hospital_registration set hospital_name=%s,hospital_director_name=%s,hospital_contact=%s,hospital_address=%s,hospital_email=%s where id=%s",(
            request.form['hospital_name'],request.form['hospital_director_name'],request.form['hospital_contact'],request.form['hospital_address'],request.form['hospital_email'],request.form['hospital_reference']
        ))
        conn.commit()
        return redirect(url_for('manage_hospital'))
@app.route('/manage_hospital_delete', methods=['GET','POST'])
@allow_for_loggined_users_only
def manage_hospital_delete():
    if request.method=='POST':
        cursor = create_connection()
        print(request.form['reference'])
        cursor.execute("delete from `hospital_registration`  WHERE `id` = %s ",
           request.form['reference']
        )
        conn.commit()
        close_connection(cursor)
        return redirect(url_for("manage_hospital"))


@app.route('/new_blood_group', methods=['GET','POST'])
@allow_for_loggined_users_only
def new_blood_group():
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("select * from blood_groups")
        row = cursor.fetchall()
        close_connection(cursor)
        return render_template('new_blood_group.html',groups=row)
    elif request.method=='POST':
        cursor = create_connection()
        cursor.execute("insert into blood_groups(blood_group) values(%s)",request.form['blood_group'])
        conn.commit()
        close_connection(cursor)
        flash("created successfully")
        return redirect(url_for('new_blood_group'))

@app.route('/group_delete', methods=['GET','POST'])
@allow_for_loggined_users_only
def blood_group_delete():
    if request.method=='POST':
        cursor = create_connection()
        print(request.form['reference'])
        cursor.execute("delete from `blood_groups`  WHERE `id` = %s ",
           request.form['reference']
        )
        conn.commit()
        close_connection(cursor)
        return redirect(url_for("new_blood_group"))

@app.route('/admin_view_availability', methods=['GET','POST'])
@allow_for_loggined_users_only
def admin_view_availability():
    if request.method=='POST':
        cursor = create_connection()
        # cursor.execute("select * from blood_availability b, blood_groups bg,hospital_registration h where b.blood_group_reference=bg.id and b.hospital_reference=h.id")
        # row = cursor.fetchall()

        cursor.execute("select id,hospital_name from hospital_registration")
        hos = cursor.fetchall()
        cursor = create_connection()
        cursor.execute("select * from blood_groups")
        row = cursor.fetchall()
        result = []

        for i in row:
            cursor.execute("select * from blood_availability where hospital_reference=%s and blood_group_reference=%s",(request.form['hospital_reference'],i[0]))
            row2 = cursor.fetchone()
            if row2 is None:
                dt = list(i)
                dt.append('0')
                result.append(tuple(dt))
            else:
                dt = list(i)
                dt.append(row2[3])
                result.append(tuple(dt))
        cursor.execute("select hospital_name from hospital_registration where id=%s",request.form['hospital_reference'])
        hosss_name=cursor.fetchone()
        session['hosss_name']=hosss_name[0]
        close_connection(cursor)
        print(row)
        print(tuple(result))
        return render_template('admin_view_blood_availability.html',groups=tuple(result),hospitals=hos,hosss_name=session['hosss_name'])

        # close_connection(cursor)
        # return render_template('admin_view_blood_availability.html',availability=row)
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("select id,hospital_name from hospital_registration")
        row = cursor.fetchall()
        close_connection(cursor)
        return render_template('admin_view_blood_availability.html',hospitals=row)



        # close_connection(cursor)
        # return render_template('admin_view_blood_availability.html',availability=row)
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("select id,hospital_name from hospital_registration")
        row = cursor.fetchall()
        close_connection(cursor)
        return render_template('admin_view_blood_availability.html',hospitals=row)

@app.route('/newpage')
def newpa():
    return render_template('newpage.html')

@app.route('/newp', methods=['GET','POST'])
def login_view_availability():
    if request.method=='POST':
        cursor = create_connection()
        # cursor.execute("select * from blood_availability b, blood_groups bg,hospital_registration h where b.blood_group_reference=bg.id and b.hospital_reference=h.id")
        # row = cursor.fetchall()

        cursor.execute("select id,hospital_name from hospital_registration")
        hos = cursor.fetchall()
        cursor = create_connection()
        cursor.execute("select * from blood_groups")
        row = cursor.fetchall()
        result = []

        for i in row:
            cursor.execute("select * from blood_availability where hospital_reference=%s and blood_group_reference=%s",(request.form['hospital_reference'],i[0]))
            row2 = cursor.fetchone()
            if row2 is None:
                dt = list(i)
                dt.append('0')
                result.append(tuple(dt))
            else:
                dt = list(i)
                dt.append(row2[3])
                result.append(tuple(dt))
        cursor.execute("select hospital_name from hospital_registration where id=%s",request.form['hospital_reference'])
        hosss_name=cursor.fetchone()
        session['hosss_name']=hosss_name[0]

        close_connection(cursor)
        print(row)
        print(tuple(result))
        return render_template('newpage.html',groups=tuple(result),hospitals=hos,hosss_name=session['hosss_name'])

        # close_connection(cursor)
        # return render_template('admin_view_blood_availability.html',availability=row)
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("select id,hospital_name from hospital_registration")
        row = cursor.fetchall()
        close_connection(cursor)
        return render_template('newpage.html',hospitals=row)



        # close_connection(cursor)
        # return render_template('admin_view_blood_availability.html',availability=row)
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("select id,hospital_name from hospital_registration")
        row = cursor.fetchall()
        close_connection(cursor)
        return render_template('newpage.html',hospitals=row)




@app.route('/admin_view_donors_under_camp_hospital', methods=['GET','POST'])
@allow_for_loggined_users_only
def admin_view_donors_under_camp_hospital():
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("select id,hospital_name from hospital_registration")
        row = cursor.fetchall()
        close_connection(cursor)
        return render_template('admin_view_donor.html',hospitals=row)
    


@app.route('/admin_view_capms', methods=['GET','POST'])
@allow_for_loggined_users_only
def admin_view_capms():
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("select id,hospital_name from hospital_registration")
        row = cursor.fetchall()
        close_connection(cursor)
        return render_template('admin_view_donor.html',hospitals=row)
    if request.method=='POST':
        cursor = create_connection()
        cursor.execute("select id,hospital_name from hospital_registration")
        row2 = cursor.fetchall()
        cursor.execute("select * from camp where hospital_reference=%s",request.form['hospital_reference'])
        row = cursor.fetchall()
        # cursor.execute("select * from donors d,blood_groups b where d.blood_group_reference=b.id and camp_reference=%s",request.form['camp_reference'])
        # row2 = cursor.fetchall()
        cursor.execute("select hospital_name from hospital_registration where id=%s",request.form['hospital_reference'])
        hoss_name=cursor.fetchone()
        session['hoss_name']=hoss_name[0]
        close_connection(cursor)
        return render_template('admin_view_donor.html', camps = row,hospitals=row2,hoss_name=session['hoss_name'])


@app.route('/admin_view_donors', methods=['GET','POST'])
@allow_for_loggined_users_only
def admin_view_donors():
    if request.method=='GET':
        return render_template('admin_view_donor.html')
    if request.method=='POST':
        cursor = create_connection()
        print("camp_reference",request.form['camp_reference'])
        cursor.execute("select id,hospital_name from hospital_registration")
        row = cursor.fetchall()
        cursor.execute("select * from donors d,blood_groups b where d.blood_group_reference=b.id and camp_reference=%s",request.form['camp_reference'])
        row2 = cursor.fetchall()
        print("donors",row2)
        cursor.execute("select camp_name from camp where id=%s",request.form['camp_reference'])
        cam_name=cursor.fetchone()
        session['cam_name']=cam_name[0]
        close_connection(cursor)
        return render_template('admin_view_donor.html',hospitals=row, donors = row2,hoss_name=session['hoss_name'],cam_name=session['cam_name'])
    


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------


@app.route('/new_camp', methods=['GET','POST'])
@allow_for_loggined_users_only
def new_camp():
    if request.method=='POST':
        cursor=create_connection()
        cursor.execute("insert into login (username,password,type,status)values(%s,%s,%s,%s)",(
            request.form['username'],request.form['password'],'camp','accepted'
        ))

        conn.commit()
        cursor.execute("INSERT INTO `camp`(`camp_name`,`camp_date`,`camp_contact_person_name`,`camp_contact_person_contact`,`camp_place`,`hospital_reference`,`login_reference`)VALUES(%s,%s,%s,%s,%s,%s,%s)",(
            request.form['name'],request.form['conducting_date'],request.form['contact_person'],request.form['contact'],request.form['conducting_place'],session['hospital_reference'],cursor.lastrowid
        ))
        conn.commit()
        flash("created successfully")
        close_connection(cursor)
        return redirect(url_for('new_camp'))
    if request.method=='GET':
        return render_template('new_camp.html',hos=session['hospital_name'])


@app.route('/manage_camp', methods=['GET','POST'])
@allow_for_loggined_users_only
def manage_camp():
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("select * from camp c,login l where c.login_reference=l.id and hospital_reference=%s",session['hospital_reference'])
        row = cursor.fetchall()
        close_connection(cursor)
        return render_template('manage_camp.html', camp=row,date_=date.today(),hos=session['hospital_name'])
    if request.method=='POST':
        cursor = create_connection()
        cursor.execute("update `camp` set `camp_name`=%s,`camp_date`=%s,`camp_contact_person_name`=%s,`camp_contact_person_contact`=%s,`camp_place`=%s where id=%s",(
            request.form['camp_name'],request.form['conducting_date'],request.form['camp_contact_person_name'],request.form['camp_contact_person_contact'],request.form['conducting_place'],request.form['camp_reference']
        ))
        conn.commit()
        flash("updated!!!!")
        close_connection(cursor)
        return redirect(url_for("manage_camp"))
@app.route('/manage_camp_delete', methods=['GET','POST'])
@allow_for_loggined_users_only
def manage_camp_delete():
    if request.method=='POST':
        cursor = create_connection()
        print(request.form['reference'])
        cursor.execute("delete from `camp`  WHERE `id` = %s ",
           request.form['reference']
        )
        conn.commit()
        close_connection(cursor)
        return redirect(url_for("manage_camp"))


@app.route('/unit_update', methods=['GET','POST'])
@allow_for_loggined_users_only
def unit_update():
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("select * from blood_groups")
        row = cursor.fetchall()
        result = []

        for i in row:
            cursor.execute("select * from blood_availability where hospital_reference=%s and blood_group_reference=%s",(session['hospital_reference'],i[0]))
            row2 = cursor.fetchone()
            if row2 is None:
                dt = list(i)
                dt.append(0)
                result.append(tuple(dt))
            else:
                dt = list(i)
                dt.append(row2[0])
                dt.append(row2[3])

                result.append(tuple(dt))

        close_connection(cursor)
        # print(row)
        print(tuple(result))
        return render_template('unit_update.html',groups=tuple(result),hos=session['hospital_name'])
    if request.method=='POST':
        cursor = create_connection()
        cursor.execute("select * from blood_availability where hospital_reference=%s and blood_group_reference=%s",(session['hospital_reference'],request.form['group_reference']))
        row = cursor.fetchone()
        if row is None:
            cursor.execute("insert into blood_availability(blood_group_reference,hospital_reference,unit_stock)values(%s,%s,%s)",(
                request.form['group_reference'],session['hospital_reference'],request.form['availability']
            ))
        else:

            cursor.execute("update blood_availability set unit_stock=%s where id=%s",(
                (request.form['availability'],request.form['update_reference'])
            ))
        conn.commit()
        close_connection(cursor)
        return redirect(url_for("unit_update"))
    

@app.route('/hospital_view_donors', methods=['GET','POST'])
@allow_for_loggined_users_only
def hospital_view_donors():
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("select * from camp where hospital_reference=%s",session['hospital_reference'])
        row = cursor.fetchall()
        close_connection(cursor)
        return render_template('hospital_view_donors.html', camps = row,hos=session['hospital_name'])
    if request.method=='POST':
        cursor = create_connection()
        cursor.execute("select * from camp where hospital_reference=%s",session['hospital_reference'])
        row = cursor.fetchall()
        cursor.execute("select * from donors d,blood_groups b where d.blood_group_reference=b.id and camp_reference=%s",request.form['camp_reference'])
        row2 = cursor.fetchall()
        cursor.execute("select camp_name from camp where id=%s",request.form['camp_reference'])
        cam_name=cursor.fetchone()
        session['cam_name']=cam_name[0]
        close_connection(cursor)
        return render_template('hospital_view_donors.html', camps = row,donors = row2,hos=session['hospital_name'],cam_name=session['cam_name'])
    


@app.route('/hospital_view_donors_update', methods=['GET','POST'])
@allow_for_loggined_users_only
def hospital_view_donors_update():
    if request.method=='POST':
        cursor = create_connection()
        cursor.execute("UPDATE `donors` SET `name` = %s,`age` = %s,`gender` = %s,`phone` = %s,`address` = %s WHERE `id` = %s ",(
            request.form['name'],request.form['age'],request.form['gender'],request.form['phone'],request.form['address'],request.form['reference']
        ))
        conn.commit()
        close_connection(cursor)
        return redirect(url_for("hospital_view_donors"))


@app.route('/hospital_view_donors_delete', methods=['GET','POST'])
@allow_for_loggined_users_only
def hospital_view_donors_delete():
    if request.method=='POST':
        cursor = create_connection()
        print(request.form['reference'])
        cursor.execute("delete from `donors`  WHERE `id` = %s ",
           request.form['reference']
        )
        conn.commit()
        close_connection(cursor)
        return redirect(url_for("hospital_view_donors"))


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------


@app.route('/view_donors_update', methods=['GET','POST'])
@allow_for_loggined_users_only
def view_donors_update():
    if request.method=='POST':
        cursor = create_connection()
        cursor.execute("UPDATE `donors` SET `name` = %s,`age` = %s,`gender` = %s,`phone` = %s,`address` = %s WHERE `id` = %s ",(
            request.form['name'],request.form['age'],request.form['gender'],request.form['phone'],request.form['address'],request.form['reference']
        ))
        conn.commit()
        close_connection(cursor)
        return redirect(url_for("view_donor"))


@app.route('/view_donors_delete', methods=['GET','POST'])
@allow_for_loggined_users_only
def view_donors_delete():
    if request.method=='POST':
        cursor = create_connection()
        print(request.form['reference'])
        cursor.execute("delete from `donors`  WHERE `id` = %s ",
           request.form['reference']
        )
        conn.commit()
        close_connection(cursor)
        return redirect(url_for("view_donor"))



@app.route('/new_donor', methods=['GET','POST'])
@allow_for_loggined_users_only
def new_donor():
    if request.method=='POST':
        cursor=create_connection()
        
        cursor.execute("INSERT INTO `donors`(`name`,`age`,`gender`,`phone`,`address`,`blood_group_reference`,`camp_reference`)VALUES(%s,%s,%s,%s,%s,%s,%s)",(
            request.form['name'],request.form['age'],request.form['gender'],request.form['contact'],request.form['address'],request.form['blood_group_reference'],session['camp_reference']
        ))
        conn.commit()
        flash("created successfully")
        close_connection(cursor)
        return redirect(url_for('new_donor'))
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("select * from blood_groups")
        row = cursor.fetchall()
        close_connection(cursor)
        return render_template('new_donor.html',blood_groups=row,camp=session['camp_name'])


@app.route('/view_donors')
@allow_for_loggined_users_only
def view_donor():
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("select * from donors d,blood_groups b where d.blood_group_reference=b.id and camp_reference=%s",session['camp_reference'])
        row2 = cursor.fetchall()
        close_connection(cursor)
    return render_template('view_donor.html',donors=row2)



@app.route('/donor_search', methods=['GET','POST'])
@allow_for_loggined_users_only
def donor_search():
    if request.method=='GET':
        cursor = create_connection()
        cursor.execute("select * from blood_groups")
        row = cursor.fetchall()
        close_connection(cursor)
        return render_template('search_donors.html',groups=row,hos=session['hospital_name'])
    if request.method=='POST':
        cursor = create_connection()
        cursor.execute("select * from donors d,blood_groups b,camp c where d.blood_group_reference=b.id and d.camp_reference=c.id and b.id=%s and c.hospital_reference=%s",(request.form['blood_group_reference'],session['hospital_reference']))
        row2 = cursor.fetchall()
        cursor.execute("select * from blood_groups")
        row = cursor.fetchall()
        cursor.execute("select blood_group from blood_groups where id=%s",request.form['blood_group_reference'])
        cam_name=cursor.fetchone()
        session['cam_name']=cam_name[0]
      
        close_connection(cursor)
        return render_template('search_donors.html',donors=row2,groups=row,hos=session['hospital_name'],cam_name=session['cam_name'])

# ------------------------------------------------------------------------------------------------------------------------------------------------------------------


if __name__ == '__main__':
    app.run(debug=True, port= '8000')
