"""Membangkitkan transformasi/job Pentaho (.ktr/.kjb) agar struktur XML konsisten. Jalankan: python etl/build_ktr.py"""
import csv, html
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
x = html.escape

CONN = """<connection><name>DW</name><server>${DB_HOST}</server><type>MYSQL</type><access>Native</access>
<database>${DB_NAME}</database><port>${DB_PORT}</port><username>${DB_USER}</username><password>${DB_PASSWORD}</password>
<servername/><data_tablespace/><index_tablespace/><attributes>
<attribute><code>EXTRA_OPTION_MYSQL.sslMode</code><attribute>${DB_SSLMODE}</attribute></attribute>
<attribute><code>EXTRA_OPTION_MYSQL.allowPublicKeyRetrieval</code><attribute>true</attribute></attribute>
<attribute><code>EXTRA_OPTION_MYSQL.characterEncoding</code><attribute>UTF-8</attribute></attribute>
<attribute><code>PORT_NUMBER</code><attribute>${DB_PORT}</attribute></attribute>
</attributes></connection>"""


def step(name, typ, body, x_=100, y_=100):
    return (f"<step><name>{x(name)}</name><type>{typ}</type><description/><distribute>Y</distribute><custom_distribution/>"
            f"<copies>1</copies><partitioning><method>none</method><schema_name/></partitioning>{body}<cluster_schema/>"
            f"<remotesteps><input/><output/></remotesteps><GUI><xloc>{x_}</xloc><yloc>{y_}</yloc><draw>Y</draw></GUI></step>")


def trans(name, desc, steps, hops):
    h = "".join(f"<hop><from>{x(a)}</from><to>{x(b)}</to><enabled>Y</enabled></hop>" for a, b in hops)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<transformation><info><name>{name}</name><description>{x(desc)}</description><trans_version/><trans_type>Normal</trans_type><directory>/</directory>
<parameters/>
<log><trans-log-table><connection/><schema/><table/></trans-log-table></log><maxdate><connection/><table/><field/><offset>0.0</offset><maxdiff>0.0</maxdiff></maxdate>
<size_rowset>10000</size_rowset><sleep_time_empty>50</sleep_time_empty><sleep_time_full>50</sleep_time_full><unique_connections>N</unique_connections><feedback_shown>Y</feedback_shown><feedback_size>50000</feedback_size><using_thread_priorities>Y</using_thread_priorities><shared_objects_file/><capture_step_performance>N</capture_step_performance><step_performance_capturing_delay>1000</step_performance_capturing_delay><step_performance_capturing_size_limit>100</step_performance_capturing_size_limit><dependencies/><partitionschemas/><slaveservers/><clusterschemas/><created_user>-</created_user><created_date>2026/11/23 00:00:00.000</created_date><modified_user>-</modified_user><modified_date>2026/11/23 00:00:00.000</modified_date></info>
<notepads/>{CONN}<order>{h}</order>{"".join(steps)}<step_error_handling/><slave-step-copy-partition-distribution/><slave_transformation>N</slave_transformation></transformation>"""


def fld(name, typ="String"):
    return (f"<field><name>{x(name)}</name><type>{typ}</type><format/><currency/><decimal/><group/>"
            f"<length>-1</length><precision>-1</precision><trim_type>none</trim_type></field>")


def csv_input(name, path, fields, x_, y_):
    flds = "".join(fld(n, t) for n, t in fields)
    return step(name, "CsvInput",
                f"<filename>{path}</filename><filename_field/><rownum>N</rownum><rownum_field/><include_filename>N</include_filename>"
                f"<separator>,</separator><enclosure>\"</enclosure><header>Y</header><buffer_size>50000</buffer_size>"
                f"<lazy_conversion>N</lazy_conversion><add_filename_result>N</add_filename_result><parallel>N</parallel>"
                f"<newline_possible>N</newline_possible><encoding>UTF-8</encoding><fields>{flds}</fields>", x_, y_)


def table_out(name, table, cols, x_, y_, truncate="N"):
    f = "".join(f"<field><column_name>{c}</column_name><stream_name>{s}</stream_name></field>" for c, s in cols)
    return step(name, "TableOutput",
                f"<connection>DW</connection><schema/><table>{table}</table><commit>5000</commit><truncate>{truncate}</truncate>"
                f"<ignore_errors>N</ignore_errors><use_batch>Y</use_batch><specify_fields>Y</specify_fields>"
                f"<partitioning_enabled>N</partitioning_enabled><partitioning_field/><partitioning_daily>N</partitioning_daily>"
                f"<partitioning_monthly>Y</partitioning_monthly><tablename_in_field>N</tablename_in_field><tablename_field/>"
                f"<tablename_in_table>Y</tablename_in_table><return_keys>N</return_keys><return_field/><fields>{f}</fields>", x_, y_)


def js(name, code, outs, x_, y_):
    o = "".join(f"<field><name>{n}</name><rename>{n}</rename><type>{t}</type><length>-1</length><precision>-1</precision><replace>N</replace></field>" for n, t in outs)
    return step(name, "ScriptValueMod",
                f"<compatible>N</compatible><optimizationLevel>9</optimizationLevel><jsScripts><jsScript><jsScript_type>0</jsScript_type>"
                f"<jsScript_name>Script 1</jsScript_name><jsScript_script><![CDATA[{code}]]></jsScript_script></jsScript></jsScripts><fields>{o}</fields>", x_, y_)


def comb(name, table, keys, ret, x_, y_):
    k = "".join(f"<key><name>{s}</name><lookup>{c}</lookup></key>" for s, c in keys)
    return step(name, "CombinationLookup",
                f"<schema/><table>{table}</table><connection>DW</connection><commit>1</commit><cache_size>9999</cache_size>"
                f"<replace>N</replace><preload_cache>N</preload_cache><crc>N</crc><crcfield>hashcode</crcfield>"
                f"<fields>{k}<return><name>{ret}</name><use_autoinc>Y</use_autoinc></return></fields>", x_, y_)


def dblookup(name, table, key, ret, x_, y_):
    return step(name, "DBLookup",
                f"<connection>DW</connection><cache>Y</cache><cache_size>0</cache_size><lookup><schema/><table>{table}</table>"
                f"<orderby/><fail_on_multiple>N</fail_on_multiple><eat_row_on_failure>N</eat_row_on_failure>"
                f"<key><name>{key[0]}</name><field>{key[1]}</field><condition>=</condition><name2/></key>"
                f"<value><name>{ret}</name><rename>{ret}</rename><default/><type>Integer</type></value></lookup>", x_, y_)


def write(fn, s):
    (ROOT / "etl" / fn).write_text(s, encoding="utf-8")


safe = lambda s: "".join(ch if ch.isalnum() else "_" for ch in s)

# ---------- 1. dim_country (data pendukung) ----------
hdr = next(csv.reader(open(ROOT / "data/country_codes.csv", encoding="utf-8")))
cc_js = """var c_iso3 = ISO3166_1_Alpha_3;
var c_name = (CLDR_display_name == null || CLDR_display_name == '') ? official_name_en : CLDR_display_name;
var c_region = (Region_Name == null || Region_Name == '') ? 'Antarctica/Lainnya' : Region_Name;
var c_sub = (Intermediate_Region_Name == null || Intermediate_Region_Name == '') ? c_region : Intermediate_Region_Name;"""
s1 = csv_input("Baca country_codes.csv", "${DATA_DIR}/country_codes.csv", [(safe(h), "String") for h in hdr], 100, 100)
s2 = js("Susun atribut negara", cc_js, [("c_iso3", "String"), ("c_name", "String"), ("c_region", "String"), ("c_sub", "String")], 320, 100)
s3 = step("Hanya kode ISO3 valid", "FilterRows",
          "<send_true_to>Muat dim_country</send_true_to><send_false_to/><compare><condition><negated>N</negated>"
          "<leftvalue>c_iso3</leftvalue><function>IS NOT NULL</function><rightvalue/></condition></compare>", 520, 100)
s4 = table_out("Muat dim_country", "dim_country",
               [("iso3", "c_iso3"), ("country_name", "c_name"), ("region_name", "c_region"), ("sub_region", "c_sub")], 720, 100)
write("tr_dim_country.ktr", trans("tr_dim_country", "Muat data pendukung kode negara ISO 3166 ke dim_country", [s1, s2, s3, s4],
      [("Baca country_codes.csv", "Susun atribut negara"), ("Susun atribut negara", "Hanya kode ISO3 valid"), ("Hanya kode ISO3 valid", "Muat dim_country")]))

# ---------- 2. fact_booking + dimensi ----------
HF = ["hotel", "is_canceled", "lead_time", "arrival_date_year", "arrival_date_month", "arrival_date_week_number", "arrival_date_day_of_month",
      "stays_in_weekend_nights", "stays_in_week_nights", "adults", "children", "babies", "meal", "country", "market_segment",
      "distribution_channel", "is_repeated_guest", "previous_cancellations", "previous_bookings_not_canceled", "reserved_room_type",
      "assigned_room_type", "booking_changes", "deposit_type", "agent", "company", "days_in_waiting_list", "customer_type", "adr",
      "required_car_parking_spaces", "total_of_special_requests", "reservation_status", "reservation_status_date"]
a = csv_input("Baca hotels.csv", "${DATA_DIR}/hotels.csv", [(h, "String") for h in HF], 80, 200)
b = step("Buang duplikat", "UniqueRowsByHashSet",
         "<store_values>N</store_values><reject_duplicate_row>N</reject_duplicate_row><error_description/><fields/>", 260, 200)
clean = """var M = {January:1,February:2,March:3,April:4,May:5,June:6,July:7,August:8,September:9,October:10,November:11,December:12};
function n(v){ return (v == null || v == '' || v == 'NULL' || v == 'NA') ? 0 : parseFloat(v); }
var adults_n = n(adults), children_n = n(children), babies_n = n(babies);
var adr_n = n(adr);
var total_nights = n(stays_in_weekend_nights) + n(stays_in_week_nights);
var month_num = M[arrival_date_month];
var arrival_date_key = parseInt(arrival_date_year, 10) * 10000 + month_num * 100 + parseInt(arrival_date_day_of_month, 10);
var rsd = reservation_status_date.split('-');
var status_date_key = parseInt(rsd[0], 10) * 10000 + parseInt(rsd[1], 10) * 100 + parseInt(rsd[2], 10);
var room_revenue = Math.round(adr_n * total_nights * 100) / 100;
var iso = (country == null || country == '' || country == 'NULL') ? 'UNK' : country;
if (iso == 'CN') iso = 'CHN';
if (iso == 'TMP') iso = 'TLS';
var iso3 = iso;
var is_direct = (market_segment == 'Direct' || market_segment == 'Corporate') ? 1 : 0;
var valid_row = (adr_n >= 0 && adr_n < 1000 && (adults_n + children_n + babies_n) > 0 && total_nights > 0 && month_num != null) ? 1 : 0;
var is_canceled_n = parseInt(is_canceled, 10), lead_time_n = parseInt(lead_time, 10), rep_n = parseInt(is_repeated_guest, 10);
var prev_canc_n = parseInt(previous_cancellations, 10), prev_kept_n = parseInt(previous_bookings_not_canceled, 10);
var changes_n = parseInt(booking_changes, 10), wait_n = parseInt(days_in_waiting_list, 10);
var park_n = parseInt(required_car_parking_spaces, 10), spec_n = parseInt(total_of_special_requests, 10);"""
outs = [("adults_n", "Integer"), ("children_n", "Integer"), ("babies_n", "Integer"), ("adr_n", "Number"), ("total_nights", "Integer"),
        ("month_num", "Integer"), ("arrival_date_key", "Integer"), ("status_date_key", "Integer"), ("room_revenue", "Number"),
        ("iso3", "String"), ("is_direct", "Integer"), ("valid_row", "Integer"), ("is_canceled_n", "Integer"), ("lead_time_n", "Integer"),
        ("rep_n", "Integer"), ("prev_canc_n", "Integer"), ("prev_kept_n", "Integer"), ("changes_n", "Integer"), ("wait_n", "Integer"),
        ("park_n", "Integer"), ("spec_n", "Integer")]
c = js("Bersihkan dan turunkan atribut", clean, outs, 440, 200)
d = step("Saring baris valid", "FilterRows",
         "<send_true_to>Nomor booking</send_true_to><send_false_to/><compare><condition><negated>N</negated><leftvalue>valid_row</leftvalue>"
         "<function>=</function><rightvalue/><value><name>constant</name><type>Integer</type><text>1</text><length>-1</length>"
         "<precision>0</precision><isnull>N</isnull><mask>#</mask></value></condition></compare>", 640, 200)
e = step("Nomor booking", "Sequence",
         "<valuename>booking_id</valuename><use_database>N</use_database><connection/><schema/><seqname>SEQ_</seqname>"
         "<use_counter>Y</use_counter><counter_name>booking_seq</counter_name><start_at>1</start_at><increment_by>1</increment_by>"
         "<max_value>999999999</max_value>", 820, 200)
f1 = comb("Lookup dim_hotel", "dim_hotel", [("hotel", "hotel_type")], "hotel_key", 1000, 80)
f2 = dblookup("Lookup dim_country", "dim_country", ("iso3", "iso3"), "country_key", 1180, 80)
f3 = comb("Lookup dim_channel", "dim_channel", [("market_segment", "market_segment"), ("distribution_channel", "distribution_channel"), ("is_direct", "is_direct")], "channel_key", 1000, 200)
f4 = comb("Lookup dim_room", "dim_room", [("reserved_room_type", "room_type")], "room_key", 1180, 200)
f5 = comb("Lookup dim_booking_terms", "dim_booking_terms", [("meal", "meal"), ("deposit_type", "deposit_type"), ("customer_type", "customer_type")], "terms_key", 1090, 320)
cols = [("booking_id", "booking_id"), ("arrival_date_key", "arrival_date_key"), ("status_date_key", "status_date_key"), ("hotel_key", "hotel_key"),
        ("country_key", "country_key"), ("channel_key", "channel_key"), ("room_key", "room_key"), ("terms_key", "terms_key"),
        ("lead_time", "lead_time_n"), ("total_nights", "total_nights"), ("adults", "adults_n"), ("children", "children_n"), ("babies", "babies_n"),
        ("adr", "adr_n"), ("room_revenue", "room_revenue"), ("is_canceled", "is_canceled_n"), ("is_repeated_guest", "rep_n"),
        ("previous_cancellations", "prev_canc_n"), ("previous_bookings_kept", "prev_kept_n"), ("booking_changes", "changes_n"),
        ("days_in_waiting_list", "wait_n"), ("parking_spaces", "park_n"), ("special_requests", "spec_n")]
g = table_out("Muat fact_booking", "fact_booking", cols, 1280, 320)
names = ["Baca hotels.csv", "Buang duplikat", "Bersihkan dan turunkan atribut", "Saring baris valid", "Nomor booking", "Lookup dim_hotel",
         "Lookup dim_country", "Lookup dim_channel", "Lookup dim_room", "Lookup dim_booking_terms", "Muat fact_booking"]
write("tr_fact_booking.ktr", trans("tr_fact_booking",
      "Baca reservasi hotel, bersihkan, isi dim_hotel/channel/room/terms, lookup negara dan date key, muat fact_booking",
      [a, b, c, d, e, f1, f2, f3, f4, f5, g], list(zip(names, names[1:]))))


# ---------- 3. Job ----------
def entry(name, typ, body, x_, y_):
    return (f"<entry><name>{name}</name><description/><type>{typ}</type>{body}<parallel>N</parallel><draw>Y</draw><nr>0</nr>"
            f"<xloc>{x_}</xloc><yloc>{y_}</yloc></entry>")


def sql_entry(name, f, x_):
    return entry(name, "SQL", f"<sql/><useVariableSubstitution>T</useVariableSubstitution><sqlfromfile>T</sqlfromfile>"
                              f"<sqlfilename>${{ETL_DIR}}/../sql/{f}</sqlfilename><sendOneStatement>F</sendOneStatement><connection>DW</connection>", x_, 100)


def tr_entry(name, x_):
    return entry(name, "TRANS", f"<filename>${{ETL_DIR}}/{name}.ktr</filename><transname/><directory/><arg_from_previous>N</arg_from_previous>"
                                f"<params_from_previous>N</params_from_previous><exec_per_row>N</exec_per_row><set_logfile>N</set_logfile>"
                                f"<set_append_logfile>N</set_append_logfile><wait_until_finished>Y</wait_until_finished>"
                                f"<follow_abort_remote>N</follow_abort_remote><pass_export>N</pass_export>"
                                f"<parameters><pass_all_parameters>Y</pass_all_parameters></parameters>", x_, 100)


ents = [entry("START", "SPECIAL", "<start>Y</start><dummy>N</dummy><repeat>N</repeat><schedulerType>0</schedulerType><intervalSeconds>0</intervalSeconds>"
              "<intervalMinutes>60</intervalMinutes><hour>12</hour><minutes>0</minutes><weekDay>1</weekDay><DayOfMonth>1</DayOfMonth>", 50, 100),
        sql_entry("Hapus tabel lama", "00_drop_all.sql", 180),
        sql_entry("Buat skema DW", "01_ddl_star_schema.sql", 320),
        tr_entry("tr_dim_country", 460),
        sql_entry("Isi dim_date dan target KPI", "02_seed_dim_date_kpi.sql", 620), tr_entry("tr_fact_booking", 800),
        entry("Sukses", "SUCCESS", "", 1000, 100)]
jn = [e.split("<name>")[1].split("</name>")[0] for e in ents]
jh = "".join(f"<hop><from>{p}</from><to>{q}</to><from_nr>0</from_nr><to_nr>0</to_nr><enabled>Y</enabled><evaluation>Y</evaluation>"
             f"<unconditional>{'Y' if p == 'START' else 'N'}</unconditional></hop>" for p, q in zip(jn, jn[1:]))
job = f"""<?xml version="1.0" encoding="UTF-8"?>
<job><name>job_etl_hotel_dw</name><description>ETL Hotel Booking ke data warehouse (DDL, seed, dim_country, fact_booking)</description><job_version/><directory>/</directory>
<parameters/>
{CONN}<entries>{"".join(ents)}</entries><hops>{jh}</hops><notepads/></job>"""
write("job_etl_hotel_dw.kjb", job)
print("ok")
