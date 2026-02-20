# from django.shortcuts import render
# import clickhouse_connect
# import pymysql
# from datetime import datetime

# def get_ch_client():
#     # return clickhouse_connect.get_client(
#     #     host='localhost',
#     #     port=8123,
#     #     username='revive_user',
#     #     password='revive_pass',
#     #     database='revive_db'
#     # )
#     return clickhouse_connect.get_client(
#         host="localhost",
#         port=8123,
#         username="default",
#         password="",
#         database="re_click_server"
#     )
    
    
# def get_mysql_conn():
#     # return pymysql.connect(
#     #     host='localhost',
#     #     user='revive_user',
#     #     password='revive_pass',
#     #     database='revive_db',
#     #     cursorclass=pymysql.cursors.DictCursor
#     # )


#     return pymysql.connect(
#         host='localhost',
#         user='re_server_user',
#         password='re_server_pass',
#         database='revive_db',
#         cursorclass=pymysql.cursors.DictCursor
#     )
    


# from django.shortcuts import render
# import clickhouse_connect
# from datetime import datetime

# def get_client(host, port, username, password, database):
#     """
#     Returns a ClickHouse client.
#     """
#     return clickhouse_connect.get_client(
#         host=host,
#         port=port,
#         username=username,
#         password=password,
#         database=database
#     )
    
    
    
    
    
# # views.py
# from django.shortcuts import render
# # from .clickhouse_client import get_client  # assuming you placed get_client in clickhouse_client.py

# def admin_dashboard(request):
#     client = get_client()

#     query = """
#         SELECT 
#             (SELECT COUNT(*) FROM rv_clients) AS total_advertisers,
#             (SELECT COUNT(*) FROM rv_campaigns) AS total_campaigns,
#             (SELECT COUNT(*) FROM rv_banners) AS total_banners,
#             (SELECT COUNT(*) FROM rv_zones) AS total_zones,
#             COALESCE((SELECT SUM(impressions) FROM rv_data_summary_ad_hourly), 0) AS total_impressions,
#             COALESCE((SELECT SUM(clicks) FROM rv_data_summary_ad_hourly), 0) AS total_clicks
#     """

#     result = client.query(query).result_rows[0]

#     total_impressions = int(result[4])
#     total_clicks = int(result[5])
#     ctr = round((total_clicks / total_impressions) * 100, 2) if total_impressions else 0

#     metrics = [
#         ("Advertisers", result[0]),
#         ("Campaigns", result[1]),
#         ("Banners", result[2]),
#         ("Zones", result[3]),
#         ("Impressions", total_impressions),
#         ("Clicks", total_clicks),
#         ("CTR (%)", ctr)
#     ]

#     return render(request, "admin_dashboard2.html", {
#         "metrics": metrics,
#         "total_impressions": total_impressions,
#         "total_clicks": total_clicks,
#         "ctr": ctr
#     })


# def all_zones(request):
#     """
#     Retrieves and displays a detailed list of all zones.
#     """
#     client = get_client()
    
#     context = {}

#     try:
#         # Query to get all zones with their total impressions
#         zones_query = """
#             SELECT
#                 T2.zoneid,
#                 T2.zonename,
#                 T2.description,
#                 T2.width,
#                 T2.height,
#                 sum(T1.actual_impressions) AS total_impressions
#             FROM rv_zones AS T2
#             LEFT JOIN rv_data_summary_zone_impression_history AS T1 ON T1.zone_id = T2.zoneid
#             GROUP BY T2.zoneid, T2.zonename, T2.description, T2.width, T2.height
#             ORDER BY T2.zoneid ASC
#         """
        
#         zones_data = client.query(zones_query).result_rows
        
#         context['zones'] = []
#         for row in zones_data:
#             zone_id, zonename, description, width, height, impressions = row
#             # Use 'or 0' to handle NULL impressions from the LEFT JOIN
#             context['zones'].append({
#                 'id': zone_id,
#                 'name': zonename,
#                 'description': description,
#                 'width': width,
#                 'height': height,
#                 'impressions': int(impressions or 0)
#             })

#     except Exception as e:
#         print(f"ClickHouse query error: {e}")
#         context['error'] = 'Could not retrieve data from the analytics server.'
    
#     return render(request, 'all_zones.html', context)


# def advertiser_campaigns_view(request):
#     # 🔹 Connect to your ClickHouse server
#     # client = clickhouse_connect.get_client(
#     #     host="localhost",    # or "127.0.0.1"
#     #     port=8123,           # HTTP port exposed by Docker
#     #     username="revive_user", 
#     #     password="revive_pass", 
#     #     database="revive_db"
#     # )

#     client = clickhouse_connect.get_client(
#         host="localhost",
#         port=8123,
#         username="default",
#         password="",
#         database="re_click_server"
#     )
#     # 🔹 Query advertisers (clients) and campaigns
#     query = """
#         SELECT 
#             T1.clientid AS advertiser_id,
#             T1.clientname AS advertiser_name,
#             COUNT(T2.campaignid) AS total_campaigns
#         FROM rv_clients AS T1
#         LEFT JOIN rv_campaigns AS T2 
#             ON T2.clientid = T1.clientid
#         GROUP BY T1.clientid, T1.clientname
#         ORDER BY T1.clientid ASC
#     """

#     result = client.query(query)

#     # Convert rows into a list of dicts
#     advertisers = [
#         {
#             "advertiser_id": row[0],
#             "advertiser_name": row[1],
#             "total_campaigns": row[2],
#         }
#         for row in result.result_rows
#     ]

#     # Pass to template
#     return render(request, "all_advertisers.html", {"advertisers": advertisers})



# from django.shortcuts import render
# import clickhouse_connect
# import pymysql

# def get_ch_client():
#     # return clickhouse_connect.get_client(
#     #     host='localhost',
#     #     port=8123,
#     #     username='revive_user',
#     #     password='revive_pass',
#     #     database='revive_db'
#     # )

#     return clickhouse_connect.get_client(
#         host="localhost",
#         port=8123,
#         username="default",
#         password="",
#         database="re_click_server"
#     )
# def get_mysql_conn():
#     # return pymysql.connect(
#     #     host='localhost',
#     #     user='revive_user',
#     #     password='revive_pass',
#     #     database='revive_db',
#     #     cursorclass=pymysql.cursors.DictCursor
#     # )
    
    
#     return pymysql.connect(
#         host='localhost',
#         user='re_server_user',
#         password='re_server_pass',
#         database='revive_db',
#         cursorclass=pymysql.cursors.DictCursor
#     )





# # All publishers
# from django.shortcuts import render
# import clickhouse_connect

# def get_client():
#     # return clickhouse_connect.get_client(
#     #     host="localhost",
#     #     port=8123,
#     #     username="revive_user",
#     #     password="revive_pass",
#     #     database="revive_db"
#     # )
    
#     return clickhouse_connect.get_client(
#         host="localhost",
#         port=8123,
#         username="default",
#         password="",
#         database="re_click_server"
#     )

# def publisher_list(request):
#     client = get_client()

#     query = """
#     SELECT 
#         aff.affiliateid AS publisher_id,
#         aff.name AS publisher_name,
#         aff.contact AS contact_name,
#         aff.email AS contact_email,
#         COUNT(z.zoneid) AS total_zones
#     FROM rv_affiliates AS aff
#     LEFT JOIN rv_zones AS z 
#         ON aff.affiliateid = z.affiliateid
#     GROUP BY aff.affiliateid, aff.name, aff.contact, aff.email
#     ORDER BY aff.affiliateid ASC
#     """

#     result = client.query(query)
#     columns = result.column_names
#     rows = result.result_rows

#     publishers = [dict(zip(columns, row)) for row in rows]

#     return render(request, "publisher_list.html", {"publishers": publishers})



# # def publisher_dashboard(request, publisher_id):
# #     return render(request, 'index.html')



# # publisher dashboard



# from django.shortcuts import render
# import clickhouse_connect
# # from pypika import Query, Table, functions as fn

# def get_client():
#     # return clickhouse_connect.get_client(
#     #     host="localhost",
#     #     port=8123,
#     #     username="revive_user",
#     #     password="revive_pass",
#     #     database="revive_db"
#     # )
    
#     return clickhouse_connect.get_client(
#         host="localhost",
#         port=8123,
#         username="default",
#         password="",
#         database="re_click_server"
#     )

# def publisher_dashboard(request, publisher_id):
#     client = get_client()

#     # --- 1. Publisher Info ---
#     query_info = f"""
#         SELECT 
#             p.account_id AS publisher_id,
#             p.account_name AS name,
#             COUNT(DISTINCT z.zoneid) AS total_zones,
#             COUNT(DISTINCT b.bannerid) AS total_banners,
#             COALESCE(SUM(s.impressions), 0) AS total_impressions,
#             COALESCE(SUM(s.clicks), 0) AS total_clicks
#         FROM re_click_server.rv_accounts AS p
#         LEFT JOIN re_click_server.rv_zones AS z ON p.account_id = z.affiliateid
#         LEFT JOIN re_click_server.rv_data_summary_ad_hourly AS s ON s.zone_id = z.zoneid
#         LEFT JOIN re_click_server.rv_banners AS b ON b.bannerid = s.ad_id
#         LEFT JOIN re_click_server.rv_campaigns AS c ON c.campaignid = b.campaignid
#         LEFT JOIN re_click_server.rv_clients AS cl ON cl.clientid = c.clientid
#         WHERE p.account_id = {publisher_id}
#         GROUP BY p.account_id, p.account_name
#     """

#     result_info = client.query(query_info).result_rows

#     publisher = None
#     if result_info:
#         row = result_info[0]
#         total_impressions = int(row[4] or 0)
#         total_clicks = int(row[5] or 0)
#         publisher = {
#             "publisher_id": row[0],
#             "name": row[1],
#             "total_zones": row[2],
#             "total_banners": row[3],
#             "total_impressions": total_impressions,
#             "total_clicks": total_clicks,
#             "ctr": round((total_clicks / total_impressions) * 100, 2) if total_impressions else 0
#         }

#     # --- 2. Zone-wise Stats ---
#     query_zones = f"""
#         SELECT 
#             z.zoneid AS zone_id,
#             z.zonename AS zone_name,
#             COUNT(DISTINCT b.bannerid) AS total_banners,
#             COALESCE(SUM(s.impressions), 0) AS total_impressions,
#             COALESCE(SUM(s.clicks), 0) AS total_clicks
#         FROM re_click_server.rv_zones AS z
#         LEFT JOIN re_click_server.rv_data_summary_ad_hourly AS s ON s.zone_id = z.zoneid
#         LEFT JOIN re_click_server.rv_banners AS b ON b.bannerid = s.ad_id
#         LEFT JOIN re_click_server.rv_campaigns AS c ON c.campaignid = b.campaignid
#         LEFT JOIN re_click_server.rv_clients AS cl ON cl.clientid = c.clientid
#         WHERE z.affiliateid = {publisher_id}
#         GROUP BY z.zoneid, z.zonename
#         ORDER BY total_impressions DESC
#     """

#     zone_result = client.query(query_zones).result_rows

#     zones = []
#     chart_labels = []
#     chart_impressions = []
#     chart_clicks = []

#     for row in zone_result:
#         zone_id, zone_name, total_banners, total_impressions, total_clicks = row
#         total_impressions = int(total_impressions or 0)
#         total_clicks = int(total_clicks or 0)
#         ctr = round((total_clicks / total_impressions) * 100, 2) if total_impressions else 0
#         zones.append({
#             "zone_id": zone_id,
#             "zone_name": zone_name,
#             "total_banners": total_banners,
#             "total_impressions": total_impressions,
#             "total_clicks": total_clicks,
#             "ctr": ctr
#         })
#         chart_labels.append(zone_name)
#         chart_impressions.append(total_impressions)
#         chart_clicks.append(total_clicks)

#     return render(request, "publisher_dashboard.html", {
#         "publisher": publisher,
#         "zones": zones,
#         "chart_labels": chart_labels,
#         "chart_impressions": chart_impressions,
#         "chart_clicks": chart_clicks
#     })




# def zone_stats(request, zone_id):
#     client = get_client()

#     query = f"""
#         SELECT 
#             z.zoneid AS zone_id,
#             z.zonename AS zone_name,
#             SUM(m.count) AS total_impressions,
#             SUM(c.count) AS total_clicks
#         FROM rv_zones AS z
#         LEFT JOIN rv_ad_zone_assoc AS az ON z.zoneid = az.zone_id
#         LEFT JOIN rv_banners AS b ON az.ad_id = b.bannerid
#         LEFT JOIN rv_data_bkt_m AS m ON b.bannerid = m.creative_id
#         LEFT JOIN rv_data_bkt_c AS c ON b.bannerid = c.creative_id
#         WHERE z.zoneid = {zone_id}
#         GROUP BY z.zoneid, z.zonename
#     """
#     result = client.query(query).result_rows

#     zone = None
#     if result:
#         zone_id, zone_name, total_impressions, total_clicks = result[0]
#         zone = {
#             "zone_id": zone_id,
#             "zone_name": zone_name,
#             "total_impressions": total_impressions or 0,
#             "total_clicks": total_clicks or 0,
#             "ctr": round((total_clicks / total_impressions) * 100, 2) if total_impressions else 0
#         }

#     return render(request, "zone_stats.html", {"zone": zone})





# def advertiser_dashboard(request, advertiser_id):
#     client = get_client()

#     # --- 1. Advertiser Overview ---
#     query_info = f"""
#         SELECT 
#             cl.clientid AS advertiser_id,
#             cl.clientname AS name,
#             COUNT(DISTINCT c.campaignid) AS total_campaigns,
#             COUNT(DISTINCT b.bannerid) AS total_banners,
#             COUNT(DISTINCT s.zone_id) AS total_zones,
#             ifNull(SUM(s.impressions), 0) AS total_impressions,
#             ifNull(SUM(s.clicks), 0) AS total_clicks
#         FROM re_click_server.rv_clients AS cl
#         LEFT JOIN re_click_server.rv_campaigns AS c 
#             ON cl.clientid = c.clientid
#         LEFT JOIN re_click_server.rv_banners AS b 
#             ON b.campaignid = c.campaignid
#         LEFT JOIN re_click_server.rv_data_summary_ad_hourly AS s 
#             ON s.ad_id = b.bannerid
#         WHERE cl.clientid = {advertiser_id}
#         GROUP BY cl.clientid, cl.clientname
#     """

#     result_info = client.query(query_info).result_rows

#     advertiser = None
#     if result_info:
#         row = result_info[0]
#         total_impressions = int(row[5] or 0)
#         total_clicks = int(row[6] or 0)
#         advertiser = {
#             "advertiser_id": row[0],
#             "name": row[1],
#             "total_campaigns": row[2],
#             "total_banners": row[3],
#             "total_zones": row[4],
#             "total_impressions": total_impressions,
#             "total_clicks": total_clicks,
#             "ctr": round((total_clicks / total_impressions) * 100, 2) if total_impressions else 0
#         }

#     # --- 2. Zone-Level Breakdown ---
#     query_zones = f"""
#         SELECT 
#             z.zoneid AS zone_id,
#             z.zonename AS zone_name,
#             COUNT(DISTINCT b.bannerid) AS total_banners,
#             ifNull(SUM(s.impressions), 0) AS total_impressions,
#             ifNull(SUM(s.clicks), 0) AS total_clicks
#         FROM re_click_server.rv_data_summary_ad_hourly AS s
#         JOIN re_click_server.rv_zones AS z ON z.zoneid = s.zone_id
#         JOIN re_click_server.rv_banners AS b ON b.bannerid = s.ad_id
#         JOIN re_click_server.rv_campaigns AS c ON c.campaignid = b.campaignid
#         JOIN re_click_server.rv_clients AS cl ON cl.clientid = c.clientid
#         WHERE cl.clientid = {advertiser_id}
#         GROUP BY z.zoneid, z.zonename
#         ORDER BY total_impressions DESC
#     """

#     zone_result = client.query(query_zones).result_rows

#     zones = []
#     chart_labels = []
#     chart_impressions = []
#     chart_clicks = []

#     for row in zone_result:
#         zone_id, zone_name, total_banners, total_impressions, total_clicks = row
#         total_impressions = int(total_impressions or 0)
#         total_clicks = int(total_clicks or 0)
#         ctr = round((total_clicks / total_impressions) * 100, 2) if total_impressions else 0
#         zones.append({
#             "zone_id": zone_id,
#             "zone_name": zone_name,
#             "total_banners": total_banners,
#             "total_impressions": total_impressions,
#             "total_clicks": total_clicks,
#             "ctr": ctr
#         })
#         chart_labels.append(zone_name)
#         chart_impressions.append(total_impressions)
#         chart_clicks.append(total_clicks)

#     return render(request, "advertiser_dashboard.html", {
#         "advertiser": advertiser,
#         "zones": zones,
#         "chart_labels": chart_labels,
#         "chart_impressions": chart_impressions,
#         "chart_clicks": chart_clicks
#     })



# def banner_stats(request, banner_id):
#     client = get_client()
#     today = datetime.today().strftime("%Y-%m-%d")

#     query = f"""
#         SELECT 
#         b.bannerid,
#         b.description,
#         SUM(m.latest_impressions) AS impressions,
#         SUM(c.latest_clicks) AS clicks
#     FROM rv_banners AS b
#     LEFT JOIN (
#         SELECT creative_id, MAX(count) AS latest_impressions
#         FROM rv_data_bkt_m
#         GROUP BY creative_id, interval_start
#     ) m ON b.bannerid = m.creative_id
#     LEFT JOIN (
#         SELECT creative_id, MAX(count) AS latest_clicks
#         FROM rv_data_bkt_c
#         GROUP BY creative_id, interval_start
#     ) c ON b.bannerid = c.creative_id
#     WHERE b.bannerid = {banner_id}
#     GROUP BY b.bannerid, b.description

#     """
#     result = client.query(query).result_rows

#     banner = None
#     if result:
#         row = result[0]
#         impressions = int(row[2] or 0)
#         clicks = int(row[3] or 0)
#         ctr = round((clicks / impressions) * 100, 2) if impressions > 0 else 0
#         banner = {
#             "id": row[0],
#             "description": row[1],
#             "impressions": impressions,
#             "clicks": clicks,
#             "ctr": ctr,
#         }

#     return render(request, "banner_stats.html", {"banner": banner})