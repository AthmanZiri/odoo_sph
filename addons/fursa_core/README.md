# FURSA Core Module

## Overview
Core module providing foundational functionality for the FURSA Youth Management Information System.

## Features
- **Geospatial Mixin**: Latitude/longitude fields with proximity search using PostGIS
- **Security Framework**: Role-based access control with 6 user groups
- **Shared Utilities**: Common models and helpers for FURSA ecosystem

## Security Groups
1. **FURSA Youth/Mentee** (Portal) - Youth members
2. **FURSA Mentor** (Portal) - Mentors
3. **FURSA Partner/Employer** (Portal) - Partners and employers
4. **FURSA Hub Staff** (Portal Elevated) - Hub staff with case management access
5. **FURSA Program Manager** (Backend) - Full management access
6. **FURSA Administrator** (Backend) - System administrators

## Models
- `fursa.geo.mixin` - Abstract model providing geospatial functionality
- `res.partner` (extended) - Added FURSA-specific flags

## Dependencies
- base
- mail
- portal
- web

## Installation
1. Copy module to Odoo addons directory
2. Update apps list
3. Install "FURSA Core"

## Technical Notes
- Uses PostGIS for efficient proximity search (falls back to Python if unavailable)
- Haversine formula for distance calculation
- Unique FURSA ID sequence (format: FURSA000001)
