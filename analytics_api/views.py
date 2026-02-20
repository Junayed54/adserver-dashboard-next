from django.db import connections
from rest_framework.views import APIView
from rest_framework.response import Response


class AdminDashboardAPIView(APIView):
    """
    Returns a summary for the admin dashboard:
    - Total advertisers
    - Total campaigns
    - Total banners
    - Total zones
    - Total impressions
    - Total clicks
    - CTR (Click Through Rate)
    """

    def get(self, request, format=None):
        with connections['revive'].cursor() as cursor:
            cursor.execute("""
                SELECT 
                    (SELECT COUNT(*) FROM rv_clients) AS total_advertisers,
                    (SELECT COUNT(*) FROM rv_campaigns) AS total_campaigns,
                    (SELECT COUNT(*) FROM rv_banners) AS total_banners,
                    (SELECT COUNT(*) FROM rv_zones) AS total_zones,
                    COALESCE((SELECT SUM(impressions) FROM rv_data_summary_ad_hourly), 0) AS total_impressions,
                    COALESCE((SELECT SUM(clicks) FROM rv_data_summary_ad_hourly), 0) AS total_clicks
            """)
            result = cursor.fetchone()

        total_impressions = int(result[4])
        total_clicks = int(result[5])
        ctr = round((total_clicks / total_impressions) * 100, 2) if total_impressions else 0

        data = {
            "total_advertisers": result[0],
            "total_campaigns": result[1],
            "total_banners": result[2],
            "total_zones": result[3],
            "total_impressions": total_impressions,
            "total_clicks": total_clicks,
            "ctr": ctr
        }

        return Response(data)

class AccountListAPIView(APIView):
    def get(self, request):

        with connections['revive'].cursor() as cursor:
            cursor.execute("""
                SELECT account_id, account_name, account_type
                FROM rv_accounts
                ORDER BY account_name ASC
            """)
            publisher_rows = cursor.fetchall()

        publishers = [
            {
                "id": row[0],
                "name": row[1],
                "account_type": row[2],
                "type": "publisher"
            }
            for row in publisher_rows
        ]

        return Response({"publishers": publishers})
    
    
class PublisherDashboardAPIView(APIView):
    """
    Returns a publisher dashboard:
    - Publisher summary
    - Zone-level stats
    - Chart data (labels, impressions, clicks)
    """

    def get(self, request, publisher_id):
        # --- 1. Publisher Info ---
        with connections['revive'].cursor() as cursor:
            cursor.execute("""
                SELECT 
                    p.account_id AS publisher_id,
                    p.account_name AS name,
                    COUNT(DISTINCT z.zoneid) AS total_zones,
                    COUNT(DISTINCT b.bannerid) AS total_banners,
                    COALESCE(SUM(s.impressions), 0) AS total_impressions,
                    COALESCE(SUM(s.clicks), 0) AS total_clicks
                FROM rv_accounts AS p
                LEFT JOIN rv_zones AS z ON p.account_id = z.affiliateid
                LEFT JOIN rv_data_summary_ad_hourly AS s ON s.zone_id = z.zoneid
                LEFT JOIN rv_banners AS b ON b.bannerid = s.ad_id
                LEFT JOIN rv_campaigns AS c ON c.campaignid = b.campaignid
                LEFT JOIN rv_clients AS cl ON cl.clientid = c.clientid
                WHERE p.account_id = %s
                GROUP BY p.account_id, p.account_name
            """, [publisher_id])
            result_info = cursor.fetchone()

        publisher = {}
        if result_info:
            total_impressions = int(result_info[4] or 0)
            total_clicks = int(result_info[5] or 0)

            publisher = {
                "publisher_id": result_info[0],
                "name": result_info[1],
                "total_zones": result_info[2],
                "total_banners": result_info[3],
                "total_impressions": total_impressions,
                "total_clicks": total_clicks,
                "ctr": round((total_clicks / total_impressions) * 100, 2) if total_impressions else 0
            }

        # --- 2. Zone-wise Stats ---
        with connections['revive'].cursor() as cursor:
            cursor.execute("""
                SELECT 
                    z.zoneid AS zone_id,
                    z.zonename AS zone_name,
                    COUNT(DISTINCT b.bannerid) AS total_banners,
                    COALESCE(SUM(s.impressions), 0) AS total_impressions,
                    COALESCE(SUM(s.clicks), 0) AS total_clicks
                FROM rv_zones AS z
                LEFT JOIN rv_data_summary_ad_hourly AS s ON s.zone_id = z.zoneid
                LEFT JOIN rv_banners AS b ON b.bannerid = s.ad_id
                LEFT JOIN rv_campaigns AS c ON c.campaignid = b.campaignid
                LEFT JOIN rv_clients AS cl ON cl.clientid = c.clientid
                WHERE z.affiliateid = %s
                GROUP BY z.zoneid, z.zonename
                ORDER BY total_impressions DESC
            """, [publisher_id])
            zone_results = cursor.fetchall()

        zones = []
        chart_labels = []
        chart_impressions = []
        chart_clicks = []

        for row in zone_results:
            zone_id, zone_name, total_banners, total_impressions, total_clicks = row
            total_impressions = int(total_impressions or 0)
            total_clicks = int(total_clicks or 0)
            ctr = round((total_clicks / total_impressions) * 100, 2) if total_impressions else 0

            zones.append({
                "zone_id": zone_id,
                "zone_name": zone_name,
                "total_banners": total_banners,
                "total_impressions": total_impressions,
                "total_clicks": total_clicks,
                "ctr": ctr
            })
            chart_labels.append(zone_name)
            chart_impressions.append(total_impressions)
            chart_clicks.append(total_clicks)

        return Response({
            "publisher": publisher,
            "zones": zones,
            "chart_labels": chart_labels,
            "chart_impressions": chart_impressions,
            "chart_clicks": chart_clicks
        })
        
        
        
class AdvertiserDashboardAPIView(APIView):
    """
    Returns an advertiser dashboard:
    - Advertiser overview (campaigns, banners, zones, impressions, clicks, CTR)
    - Zone-level breakdown
    """

    def get(self, request, advertiser_id):
        # --- 1. Advertiser Overview ---
        with connections['revive'].cursor() as cursor:
            cursor.execute("""
                SELECT 
                    cl.clientid AS advertiser_id,
                    cl.clientname AS name,
                    COUNT(DISTINCT c.campaignid) AS total_campaigns,
                    COUNT(DISTINCT b.bannerid) AS total_banners,
                    COUNT(DISTINCT s.zone_id) AS total_zones,
                    COALESCE(SUM(s.impressions), 0) AS total_impressions,
                    COALESCE(SUM(s.clicks), 0) AS total_clicks
                FROM rv_clients AS cl
                LEFT JOIN rv_campaigns AS c ON cl.clientid = c.clientid
                LEFT JOIN rv_banners AS b ON b.campaignid = c.campaignid
                LEFT JOIN rv_data_summary_ad_hourly AS s ON s.ad_id = b.bannerid
                WHERE cl.clientid = %s
                GROUP BY cl.clientid, cl.clientname
            """, [advertiser_id])
            result_info = cursor.fetchone()

        advertiser = None
        if result_info:
            total_impressions = int(result_info[5] or 0)
            total_clicks = int(result_info[6] or 0)

            advertiser = {
                "advertiser_id": result_info[0],
                "name": result_info[1],
                "total_campaigns": result_info[2],
                "total_banners": result_info[3],
                "total_zones": result_info[4],
                "total_impressions": total_impressions,
                "total_clicks": total_clicks,
                "ctr": round((total_clicks / total_impressions) * 100, 2) if total_impressions else 0
            }

        # --- 2. Zone-Level Breakdown ---
        with connections['revive'].cursor() as cursor:
            cursor.execute("""
                SELECT 
                    z.zoneid AS zone_id,
                    z.zonename AS zone_name,
                    COUNT(DISTINCT b.bannerid) AS total_banners,
                    COALESCE(SUM(s.impressions), 0) AS total_impressions,
                    COALESCE(SUM(s.clicks), 0) AS total_clicks
                FROM rv_data_summary_ad_hourly AS s
                JOIN rv_zones AS z ON z.zoneid = s.zone_id
                JOIN rv_banners AS b ON b.bannerid = s.ad_id
                JOIN rv_campaigns AS c ON c.campaignid = b.campaignid
                JOIN rv_clients AS cl ON cl.clientid = c.clientid
                WHERE cl.clientid = %s
                GROUP BY z.zoneid, z.zonename
                ORDER BY total_impressions DESC
            """, [advertiser_id])
            zone_rows = cursor.fetchall()

        zones = []
        for row in zone_rows:
            zone_id, zone_name, total_banners, impressions, clicks = row
            impressions = int(impressions or 0)
            clicks = int(clicks or 0)
            ctr_val = round((clicks / impressions) * 100, 2) if impressions else 0

            zones.append({
                "zone_id": zone_id,
                "zone_name": zone_name,
                "total_banners": total_banners,
                "total_impressions": impressions,
                "total_clicks": clicks,
                "ctr": ctr_val
            })

        return Response({
            "advertiser": advertiser,
            "zones": zones,
        })