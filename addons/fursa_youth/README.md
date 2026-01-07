# FURSA Youth Database Module

## Overview
Youth database and profile management module for the FURSA system. Handles youth registration, skills assessment, profile completion tracking, and GDPR compliance.

## Features

### Youth Profile Management (FR-1)
- **Unique FURSA ID**: Sequential ID for each youth (FURSA000001, FURSA000002, etc.)
- **Comprehensive Profiles**: Bio, occupation, education, work history, documents
- **Profile Completion Tracking**: Weighted scoring system (0-100%)
- **Gamification**: Bronze/Silver/Gold badges based on completion

### Skills & Interests (FR-1.4)
- **Skills Management**: Technical, soft, language, digital, vocational skills
- **Interest Tracking**: Hierarchical career interests and sectors
- **Assessment Integration**: Links to Odoo Survey module for skills/interest assessments

### Privacy & GDPR (FR-1.6)
- **Data Sharing Consent**: Youth control data sharing with partners
- **Profile Visibility**: Public, Partners Only, or Private
- **Right to be Forgotten**: GDPR-compliant data deletion workflow (anonymization)

### Data Management Tools (FR-1.5)
- **Duplicate Detection**: Fuzzy matching on name, email, phone (configurable threshold)
- **Bulk Import**: CSV import with preview, skip/update duplicates, detailed logging
- **Data Validation**: Email format, phone format, required fields
- **Change Tracking**: Full audit trail via mail.tracking

## Models

### `fursa.mentee.profile`
Main youth profile model extending `res.partner`.

**Key Fields:**
- `fursa_id` - Unique identifier
- `profile_completion` - Calculated percentage (0-100)
- `profile_badge` - none/bronze/silver/gold
- `skill_ids` - Many2many to skills
- `interest_ids` - Many2many to interests
- `data_sharing_consent` - Boolean
- `profile_visibility` - Selection (public/partners/private)

**Profile Completion Scoring:**
- Basic info (30%): bio, occupation, DOB, gender, education
- Skills & Interests (40%): skills (20%), interests (20%)
- Documents & Location (20%): CV (10%), location (10%)
- Additional info (10%): work history, field of study

### `fursa.skill`
Skills catalog with categories.

**Categories:**
- Technical Skills
- Soft Skills
- Language Skills
- Digital Literacy
- Vocational Skills

### `fursa.interest`
Career interests with hierarchical structure (parent/child).

### `fursa.gdpr.request`
GDPR data deletion requests.

**Workflow:** pending → approved → processing → completed

## Wizards

### Duplicate Detection
- Fuzzy matching using SequenceMatcher
- Configurable similarity threshold (default 80%)
- Name (40%), Email (30%), Phone (30%) weighting
- Merge functionality

### Bulk Import
- CSV/XLSX support
- Preview first 10 records
- Skip or update duplicates
- Detailed import log
- Template download

## Security

### Access Rights
- **Youth**: Read/write own profile only
- **Mentors**: Read assigned mentees
- **Partners**: Read consented profiles (public/partners visibility)
- **Hub Staff**: Read/write all active profiles
- **Program Managers**: Full access

### Record Rules
- Youth: `[('partner_id.user_ids', 'in', [user.id])]`
- Partners: `[('profile_visibility', 'in', ['public', 'partners']), ('data_sharing_consent', '=', True)]`
- Hub Staff: `[('active', '=', True)]`

## Views

### Backend
- **Kanban**: Card view with badges and progress
- **Tree**: List with key fields and progress bar
- **Form**: Detailed form with notebook tabs (Profile, Skills/Interests, Privacy, Notes)
- **Search**: Advanced filters and grouping

### Portal
- **My Profile**: Youth portal view with progress tracking
- Profile completion progress bar
- Badge display
- Skills/interests tags
- Edit profile link

## Sample Data
- 13 pre-loaded skills (technical, soft, digital, vocational)
- 12 pre-loaded interests with hierarchical structure

## Dependencies
- fursa_core
- survey (for skills/interests assessments)
- portal
- mail
- contacts

## Installation
1. Install `fursa_core` first
2. Install `fursa_youth`
3. Sample skills and interests will be loaded automatically

## Usage

### For Program Managers
1. Navigate to FURSA → Youth Management → Youth Profiles
2. Create/import youth profiles
3. Use Tools → Detect Duplicates to find potential duplicates
4. Use Tools → Bulk Import to import CSV files

### For Youth (Portal)
1. Login to portal
2. Navigate to My Profile
3. Complete profile fields to increase completion percentage
4. Take skills/interests assessments
5. Upload CV/resume

## Technical Notes
- Profile completion is computed and stored for performance
- Email uniqueness is enforced via constraint
- GDPR deletion anonymizes data instead of hard delete
- Supports offline data collection (future enhancement)
