# -*- coding: utf-8 -*-

from odoo import models, fields, api
import math


class GeoMixin(models.AbstractModel):
    """
    Abstract mixin providing geospatial functionality for FURSA models.
    Includes latitude/longitude fields and proximity search capabilities.
    """
    _name = 'fursa.geo.mixin'
    _description = 'Geospatial Mixin'

    latitude = fields.Float(
        string='Latitude',
        digits=(10, 7),
        help='Geographical latitude coordinate'
    )
    longitude = fields.Float(
        string='Longitude',
        digits=(10, 7),
        help='Geographical longitude coordinate'
    )
    
    geo_point = fields.Char(
        string='Geo Point',
        compute='_compute_geo_point',
        store=True,
        help='Combined lat,lng for display'
    )

    @api.depends('latitude', 'longitude')
    def _compute_geo_point(self):
        """Compute combined geo point string."""
        for record in self:
            if record.latitude and record.longitude:
                record.geo_point = f"{record.latitude},{record.longitude}"
            else:
                record.geo_point = False

    def _calculate_distance(self, lat1, lon1, lat2, lon2):
        """
        Calculate distance between two points using Haversine formula.
        Returns distance in kilometers.
        
        :param lat1: Latitude of point 1
        :param lon1: Longitude of point 1
        :param lat2: Latitude of point 2
        :param lon2: Longitude of point 2
        :return: Distance in kilometers
        """
        if not all([lat1, lon1, lat2, lon2]):
            return float('inf')
        
        # Radius of Earth in kilometers
        R = 6371.0
        
        # Convert to radians
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Haversine formula
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        distance = R * c
        return distance

    def search_nearby(self, lat, lon, radius_km):
        """
        Search records within specified radius using PostGIS (if available).
        Falls back to Python calculation if PostGIS is not available.
        
        :param lat: Center latitude
        :param lon: Center longitude
        :param radius_km: Search radius in kilometers (2, 5, or 10)
        :return: Recordset of nearby records
        """
        if not lat or not lon:
            return self.browse([])
        
        # Try PostGIS first (more efficient for large datasets)
        try:
            query = """
                SELECT id FROM {table}
                WHERE ST_DWithin(
                    ST_MakePoint(longitude, latitude)::geography,
                    ST_MakePoint(%s, %s)::geography,
                    %s
                )
                AND latitude IS NOT NULL 
                AND longitude IS NOT NULL
            """.format(table=self._table)
            
            self.env.cr.execute(query, (lon, lat, radius_km * 1000))
            ids = [row[0] for row in self.env.cr.fetchall()]
            return self.browse(ids)
        except Exception:
            # Fallback to Python calculation
            all_records = self.search([
                ('latitude', '!=', False),
                ('longitude', '!=', False)
            ])
            
            nearby_ids = []
            for record in all_records:
                distance = self._calculate_distance(lat, lon, record.latitude, record.longitude)
                if distance <= radius_km:
                    nearby_ids.append(record.id)
            
            return self.browse(nearby_ids)
