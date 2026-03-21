-- Carriers (insert before loads due to foreign key references)
INSERT INTO carriers (id, mc_number, dot_number, company_name, contact_name, contact_phone, contact_email, equipment_types, preferred_lanes, safety_rating, insurance_expiry, payment_terms, verified, verified_at)
VALUES
    ('cr-midwest-001', 'MC-100001', 'DOT-500001', 'Midwest Express Freight LLC', 'Mike Johnson', '312-555-0101', 'dispatch@midwestexpress.com', '["dry_van", "flatbed"]', '[{"origin": "Chicago, IL", "destination": "Dallas, TX"}, {"origin": "Chicago, IL", "destination": "Indianapolis, IN"}]', 'Satisfactory', '2027-03-15', 'Net 30', 1, '2026-01-10T09:00:00'),
    ('cr-sunbelt-002', 'MC-100002', 'DOT-500002', 'Sun Belt Carriers Inc', 'Maria Garcia', '404-555-0202', 'ops@sunbeltcarriers.com', '["reefer", "dry_van"]', '[{"origin": "Atlanta, GA", "destination": "Miami, FL"}, {"origin": "Miami, FL", "destination": "Jacksonville, FL"}]', 'Satisfactory', '2027-06-20', 'Net 30', 1, '2026-02-05T14:30:00'),
    ('cr-pacific-003', 'MC-100003', 'DOT-500003', 'Pacific Coast Logistics', 'David Chen', '213-555-0303', 'freight@pacificcoast.com', '["flatbed", "step_deck"]', '[{"origin": "Los Angeles, CA", "destination": "Phoenix, AZ"}, {"origin": "Seattle, WA", "destination": "Portland, OR"}]', 'Satisfactory', '2027-09-01', 'Net 15', 1, '2026-01-20T11:00:00'),
    ('cr-plains-004', 'MC-100004', 'DOT-500004', 'Great Plains Transport Co', 'Robert Williams', '816-555-0404', 'dispatch@greatplains.com', '["dry_van"]', '[{"origin": "Denver, CO", "destination": "Kansas City, MO"}, {"origin": "Kansas City, MO", "destination": "Chicago, IL"}]', 'Satisfactory', '2027-04-10', 'Net 30', 1, '2026-03-01T08:00:00'),
    ('cr-eastern-005', 'MC-100005', 'DOT-500005', 'Eastern Seaboard Hauling', 'Sarah Thompson', '212-555-0505', 'ops@easternseaboard.com', '["dry_van", "reefer"]', '[{"origin": "New York, NY", "destination": "Boston, MA"}, {"origin": "New York, NY", "destination": "Philadelphia, PA"}]', 'Satisfactory', '2027-07-15', 'Net 45', 1, '2026-02-15T10:00:00'),
    ('cr-lonestar-006', 'MC-100006', 'DOT-500006', 'Lone Star Freight Services', 'Carlos Rodriguez', '214-555-0606', 'dispatch@lonestarfreight.com', '["flatbed", "dry_van"]', '[{"origin": "Dallas, TX", "destination": "Houston, TX"}, {"origin": "Dallas, TX", "destination": "San Antonio, TX"}]', 'Satisfactory', '2027-05-30', 'Net 30', 1, '2026-01-05T13:00:00'),
    ('cr-mountain-007', 'MC-100007', 'DOT-500007', 'Mountain West Trucking', 'James Anderson', '303-555-0707', 'freight@mountainwest.com', '["reefer"]', '[{"origin": "Denver, CO", "destination": "Salt Lake City, UT"}, {"origin": "Denver, CO", "destination": "Kansas City, MO"}]', 'Conditional', '2027-02-28', 'Net 30', 1, '2026-03-10T09:30:00'),
    ('cr-gulf-008', 'MC-100008', 'DOT-500008', 'Gulf Coast Carriers LLC', 'Patricia Davis', '713-555-0808', 'ops@gulfcoastcarriers.com', '["dry_van", "step_deck"]', '[{"origin": "Houston, TX", "destination": "Memphis, TN"}, {"origin": "Miami, FL", "destination": "Jacksonville, FL"}]', 'Satisfactory', '2027-08-20', 'Net 30', 1, '2026-02-20T15:00:00');

-- Facilities
INSERT INTO facilities (id, name, city, state, zip, open_time, close_time, dock_count, equipment_types, notes)
VALUES
    ('fc-chicago-001', 'Acme Chicago Distribution Center', 'Chicago', 'IL', '60601', '06:00', '18:00', 8, '["dry_van", "flatbed", "reefer", "step_deck"]', 'Main Midwest hub. Appointment required for all pickups.'),
    ('fc-dallas-002', 'DFW Regional Warehouse', 'Dallas', 'TX', '75201', '07:00', '17:00', 6, '["dry_van", "flatbed", "step_deck"]', 'No reefer docks. Lumper service available on-site.'),
    ('fc-miami-003', 'Southeast Cold Storage', 'Miami', 'FL', '33101', '06:00', '16:00', 4, '["reefer", "dry_van"]', 'Temperature-controlled facility. Reefer units must maintain 34F on arrival.'),
    ('fc-losangeles-004', 'Pacific Freight Terminal', 'Los Angeles', 'CA', '90001', '05:00', '19:00', 10, '["dry_van", "flatbed", "reefer", "step_deck"]', 'High-volume terminal. Extended hours for intermodal transfers.'),
    ('fc-newyork-005', 'Metro Northeast Hub', 'New York', 'NY', '10001', '06:00', '18:00', 6, '["dry_van", "reefer"]', 'Street-level loading only. No step deck access. 53ft max trailer length.');

-- Loads
INSERT INTO loads (id, status, origin_city, origin_state, origin_zip, destination_city, destination_state, destination_zip, pickup_datetime, delivery_datetime, equipment_type, loadboard_rate, rate_per_mile, miles, weight, commodity_type, num_pieces, dimensions, notes, carrier_id, shipper_id)
VALUES
    ('ld-chi-dal-001', 'posted', 'Chicago', 'IL', '60601', 'Dallas', 'TX', '75201', '2026-04-08T08:00:00', '2026-04-09T16:00:00', 'dry_van', 2208.00, 2.40, 920, 42000, 'Auto Parts', 24, '48x40x48', 'No touch freight. Driver assist not available.', NULL, 'shipper-acme-001'),
    ('ld-lax-phx-002', 'posted', 'Los Angeles', 'CA', '90001', 'Phoenix', 'AZ', '85001', '2026-04-09T06:00:00', '2026-04-09T18:00:00', 'flatbed', 1054.50, 2.85, 370, 35000, 'Steel Beams', 8, '240x12x12', 'Tarping required. Oversized load permit on file.', NULL, 'shipper-pacific-002'),
    ('ld-atl-mia-003', 'posted', 'Atlanta', 'GA', '30301', 'Miami', 'FL', '33101', '2026-04-10T07:00:00', '2026-04-11T10:00:00', 'reefer', 2046.00, 3.10, 660, 38000, 'Frozen Seafood', 16, '48x40x40', 'Must maintain 0F. Continuous temp monitoring required.', NULL, 'shipper-southern-003'),
    ('ld-hou-mem-004', 'posted', 'Houston', 'TX', '77001', 'Memphis', 'TN', '38101', '2026-04-08T10:00:00', '2026-04-09T14:00:00', 'dry_van', 1755.00, 2.25, 780, 44000, 'Consumer Electronics', 32, '48x40x48', 'High-value load. Seal required at origin.', NULL, 'shipper-gulf-004'),
    ('ld-sea-pdx-005', 'posted', 'Seattle', 'WA', '98101', 'Portland', 'OR', '97201', '2026-04-11T09:00:00', '2026-04-11T15:00:00', 'flatbed', 560.00, 3.20, 175, 28000, 'Lumber', 12, '192x12x12', 'Load secured with straps. No chains.', NULL, 'shipper-northwest-005'),
    ('ld-nyc-bos-006', 'posted', 'New York', 'NY', '10001', 'Boston', 'MA', '02101', '2026-04-09T11:00:00', '2026-04-09T20:00:00', 'dry_van', 623.50, 2.90, 215, 30000, 'Retail Goods', 40, '48x40x48', 'Dock appointment required at delivery.', NULL, 'shipper-metro-006'),
    ('ld-den-kc-007', 'posted', 'Denver', 'CO', '80201', 'Kansas City', 'MO', '64101', '2026-04-10T06:00:00', '2026-04-10T20:00:00', 'reefer', 1770.00, 2.95, 600, 40000, 'Pharmaceutical', 20, '48x40x36', 'Temperature range 36-46F. Chain of custody documentation required.', NULL, 'shipper-mountain-007'),
    ('ld-nash-clt-008', 'posted', 'Nashville', 'TN', '37201', 'Charlotte', 'NC', '28201', '2026-04-12T08:00:00', '2026-04-12T18:00:00', 'step_deck', 1107.00, 2.70, 410, 48000, 'Industrial Machinery', 4, '120x96x84', 'Overweight permit required. Escort vehicle arranged.', NULL, 'shipper-southeast-008'),
    ('ld-phx-lv-009', 'covered', 'Phoenix', 'AZ', '85001', 'Las Vegas', 'NV', '89101', '2026-04-08T07:00:00', '2026-04-08T14:00:00', 'dry_van', 750.00, 2.50, 300, 25000, 'Building Materials', 18, '48x40x48', 'Standard delivery. No special requirements.', 'cr-pacific-003', 'shipper-desert-009'),
    ('ld-chi-ind-010', 'covered', 'Chicago', 'IL', '60601', 'Indianapolis', 'IN', '46201', '2026-04-09T08:00:00', '2026-04-09T14:00:00', 'flatbed', 555.00, 3.00, 185, 32000, 'Structural Steel', 6, '240x12x12', 'Tarping required per shipper specs.', 'cr-midwest-001', 'shipper-acme-001'),
    ('ld-dal-sat-011', 'in_transit', 'Dallas', 'TX', '75201', 'San Antonio', 'TX', '78201', '2026-04-07T09:00:00', '2026-04-07T17:00:00', 'reefer', 715.00, 2.60, 275, 36000, 'Fresh Produce', 22, '48x40x36', 'Must maintain 34F. Reject if above 40F on arrival.', 'cr-lonestar-006', 'shipper-texas-010'),
    ('ld-mia-jax-012', 'delivered', 'Miami', 'FL', '33101', 'Jacksonville', 'FL', '32099', '2026-04-05T06:00:00', '2026-04-05T16:00:00', 'dry_van', 811.75, 2.35, 345, 28000, 'Packaged Food', 30, '48x40x48', 'FIFO unloading required at destination.', 'cr-sunbelt-002', 'shipper-southern-003');

-- Calls (6 sample calls with realistic transcripts)
INSERT INTO calls (id, load_id, carrier_id, agent_type, direction, status, classification, sentiment, transcript, extracted_params, negotiation_rounds, final_rate, duration_seconds, created_at, completed_at)
VALUES
    ('cl-sales-001', 'ld-chi-dal-001', 'cr-midwest-001', 'sales', 'inbound', 'completed', 'booked', 'positive',
     'Carrier: Hey there, this is Mike Johnson with Midwest Express, MC number MC-100001. I''m looking for loads heading out of Chicago today.
Agent: Hi Mike, thanks for calling in. Let me pull up your MC number real quick... MC-100001, Midwest Express Freight LLC, verified and in good standing. I''ve got a few options for you. What equipment are you running?
Carrier: I''ve got a dry van sitting empty at our Chicago yard right now.
Agent: Perfect. I''ve got a dry van load going Chicago to Dallas — load ID ld-chi-dal-001. It''s 920 miles, 42,000 pounds of auto parts, 24 pieces. Pickup is April 8th at 8 AM, delivery April 9th by 4 PM. No touch freight.
Carrier: Dallas works for us, we run that lane all the time. What''s the rate on it?
Agent: We''re looking at $2.40 per mile on this one, so $2,208 all-in.
Carrier: $2.40 is pretty light for that lane right now. I''d need at least $2.80 per mile to make that work.
Agent: I hear you Mike, but $2.80 is above what we can do on this one. I can come up to $2.52 per mile — that puts you at $2,318.
Carrier: That''s still a bit low. I could do $2.65 and we''ve got a deal.
Agent: Tell you what, I can meet you at $2.55 per mile — $2,346 all-in. That''s my best number on this load.
Carrier: $2.55... alright, yeah, let''s do it. Book it.
Agent: Great, you''re booked on load ld-chi-dal-001, Chicago to Dallas, $2.55 per mile. I''m going to transfer you over to scheduling to get your pickup appointment set up at Acme Chicago Distribution Center. Anything else you need?
Carrier: Nope, that''s it. Thanks.
Agent: Thanks Mike, transferring you now.',
     '{"mc_number": "MC-100001", "carrier_name": "Midwest Express Freight LLC", "load_id": "ld-chi-dal-001", "origin": "Chicago, IL", "destination": "Dallas, TX", "equipment_type": "dry_van", "agreed_rate": 2.55}',
     '[{"round": 1, "carrier_offer": 2.80, "agent_response": 2.40, "action": "counter"}, {"round": 2, "carrier_offer": 2.65, "agent_response": 2.52, "action": "counter"}, {"round": 3, "carrier_offer": 2.55, "agent_response": 2.55, "action": "accept"}]',
     2.55, 342, '2026-04-07T09:15:00', '2026-04-07T09:20:42'),

    ('cl-sales-002', 'ld-atl-mia-003', 'cr-mountain-007', 'sales', 'inbound', 'completed', 'declined', 'neutral',
     'Carrier: Hi, this is James Anderson calling from Mountain West Trucking, MC-100007. You got any reefer loads available?
Agent: Hey James, let me verify your MC... MC-100007, Mountain West Trucking, verified. I do have a reefer load for you. Atlanta to Miami, 660 miles, frozen seafood — 38,000 pounds. Pickup April 10th, delivery April 11th. Must maintain 0 degrees Fahrenheit the whole way.
Carrier: Atlanta to Miami, that''s a decent lane. What are you paying?
Agent: We''re at $3.10 per mile on this one, $2,046 all-in. It''s a premium commodity so the rate reflects that.
Carrier: $3.10? No way. Reefer fuel costs are through the roof right now, and 0 degrees means my unit is running full blast the entire trip. I''d need $4.00 per mile minimum.
Agent: I understand the reefer costs James, but $4.00 is well above our ceiling on this lane. Best and final I can offer is $3.88 per mile.
Carrier: $3.88 still doesn''t work for me on a 0-degree load. I appreciate the offer but I''m going to have to pass on this one.
Agent: No problem James, I understand. If anything changes on your end or we get something on your preferred lanes, we''ll give you a call. Have a good one.
Carrier: Thanks, you too.',
     '{"mc_number": "MC-100007", "carrier_name": "Mountain West Trucking"}',
     '[]',
     NULL, 185, '2026-04-07T10:30:00', '2026-04-07T10:33:05'),

    ('cl-sales-003', NULL, NULL, 'sales', 'inbound', 'completed', 'failed_verification', 'frustrated',
     'Carrier: Yeah hi, I''m calling about some loads you got posted. This is Tony with Express National, MC number MC-999999.
Agent: Hi Tony, thanks for calling. Let me look up your MC number... MC-999999. I''m showing that MC number is coming back as not found in the FMCSA database. Could you double-check that number for me?
Carrier: That''s the right number, MC-999999. We just got it last month.
Agent: I ran it again and unfortunately it''s still not coming up as a registered carrier with the FMCSA. We do require active FMCSA registration before we can dispatch any loads. If you recently registered, it may take a few days to appear in the system.
Carrier: That''s ridiculous, we''ve been running for years. Your system must be broken.
Agent: I understand that''s frustrating. For security and compliance purposes, we do need a valid MC number on file. If you can send your operating authority documentation to our compliance team, we can get this sorted out. Would you like that email address?
Carrier: No, forget it. I''ll call someone else.',
     '{}',
     '[]',
     NULL, 95, '2026-04-07T11:05:00', '2026-04-07T11:06:35'),

    ('cl-sched-001', 'ld-chi-dal-001', 'cr-midwest-001', 'scheduler', 'outbound', 'completed', 'booked', 'positive',
     'Agent: Hi, this is the FreightFlow scheduling desk calling for Midwest Express regarding load ld-chi-dal-001, Chicago to Dallas. Is this Mike Johnson?
Carrier: Yeah, this is Mike. We just got booked on that one.
Agent: That''s right. I need to get your pickup appointment set at Acme Chicago Distribution Center. They''ve got availability tomorrow April 8th. I can get you a 10:00 AM slot — does that work with your driver''s hours?
Carrier: 10 AM works great. My driver is in Chicago already, he can be there first thing.
Agent: Perfect. I''ve got you confirmed for a 10:00 AM pickup at Acme Chicago Distribution Center, April 8th. Your confirmation number is APT-A1B2C3D4. The facility has 8 docks and they require appointments for all pickups. Any questions?
Carrier: Nope, 10 AM, APT-A1B2C3D4. We''re good. Thanks.
Agent: Great, you''re all set Mike. Safe travels.',
     '{"load_id": "ld-chi-dal-001", "facility": "Acme Chicago Distribution Center", "appointment_time": "2026-04-08T10:00:00", "confirmation_number": "APT-A1B2C3D4"}',
     '[]',
     NULL, 156, '2026-04-07T09:25:00', '2026-04-07T09:27:36'),

    ('cl-check-001', 'ld-dal-sat-011', 'cr-lonestar-006', 'check_call', 'outbound', 'completed', 'booked', 'positive',
     'Agent: Hi, this is FreightFlow calling for Lone Star Freight regarding load ld-dal-sat-011, Dallas to San Antonio. Can I get a quick status update?
Carrier: Yeah, this is Carlos. Driver''s on the road right now, everything is going smooth.
Agent: Great to hear. Can you give me a current location and ETA?
Carrier: He''s just south of Waco on I-35, making good time. Should be at the delivery in San Antonio in about two hours.
Agent: Perfect, so approximately 2 hours out. Any issues with the reefer unit? Load is fresh produce, needs to stay at 34 degrees.
Carrier: Reefer is running fine, temp is holding steady at 33 degrees. No issues at all.
Agent: Excellent. Thanks Carlos, I''ll update the system. We''ll check back if anything changes on our end.',
     '{"load_id": "ld-dal-sat-011", "current_location": "South of Waco, TX on I-35", "eta_hours": 2, "reefer_temp": 33, "status": "on_time"}',
     '[]',
     NULL, 87, '2026-04-07T13:00:00', '2026-04-07T13:01:27'),

    ('cl-check-002', 'ld-dal-sat-011', 'cr-lonestar-006', 'check_call', 'outbound', 'completed', 'transferred', 'negative',
     'Agent: Hi Carlos, FreightFlow again checking in on load ld-dal-sat-011, Dallas to San Antonio. We had you about 2 hours out last time. What''s the current status?
Carrier: Yeah, we''ve got a problem. Driver called in — he''s got a flat tire on the trailer. He''s pulled over near Temple, about 70 miles north of San Antonio.
Agent: Sorry to hear that. Is the driver safe? And what''s the situation with the reefer unit?
Carrier: Driver''s fine, he''s on the shoulder. Reefer is still running off the truck engine so the temp is okay for now. But he needs a tire service out there.
Agent: Understood. What''s your estimated delay?
Carrier: Tire service says about 3 hours before they can get to him. So we''re looking at a 3-hour delay minimum on the delivery.
Agent: That''s going to push delivery past the window. Fresh produce at 34 degrees — we need to make sure that reefer stays running. I''m going to escalate this to our dispatch team so they can coordinate with the receiver on the delay. Let me transfer you.
Carrier: Yeah, please do. We want to get this sorted out.',
     '{"load_id": "ld-dal-sat-011", "current_location": "Temple, TX - shoulder of I-35", "issue": "flat_tire", "delay_hours": 3, "reefer_status": "running", "reefer_temp": 34}',
     '[]',
     NULL, 134, '2026-04-07T15:00:00', '2026-04-07T15:02:14');

-- Call Events (transcript chunks for calls 1 and 4)
INSERT INTO call_events (call_id, timestamp, event_type, speaker, content)
VALUES
    ('cl-sales-001', '2026-04-07T09:15:00', 'transcript_chunk', 'carrier', 'Hey there, this is Mike Johnson with Midwest Express, MC number MC-100001. I''m looking for loads heading out of Chicago today.'),
    ('cl-sales-001', '2026-04-07T09:15:45', 'transcript_chunk', 'agent', 'Hi Mike, thanks for calling in. Let me pull up your MC number... MC-100001, Midwest Express Freight LLC, verified and in good standing. What equipment are you running?'),
    ('cl-sales-001', '2026-04-07T09:16:30', 'transcript_chunk', 'agent', 'I''ve got a dry van load going Chicago to Dallas — load ID ld-chi-dal-001. 920 miles, 42,000 pounds of auto parts. Pickup April 8th at 8 AM, delivery April 9th by 4 PM. We''re at $2.40 per mile.'),
    ('cl-sales-001', '2026-04-07T09:18:00', 'transcript_chunk', 'carrier', '$2.40 is pretty light for that lane. I''d need at least $2.80 per mile to make that work.'),
    ('cl-sales-001', '2026-04-07T09:20:30', 'transcript_chunk', 'agent', 'I can meet you at $2.55 per mile — $2,346 all-in. You''re booked on load ld-chi-dal-001. Transferring you to scheduling now.'),
    ('cl-sched-001', '2026-04-07T09:25:00', 'transcript_chunk', 'agent', 'Hi, this is the FreightFlow scheduling desk calling for Midwest Express regarding load ld-chi-dal-001. I need to get your pickup appointment set at Acme Chicago Distribution Center.'),
    ('cl-sched-001', '2026-04-07T09:25:45', 'transcript_chunk', 'carrier', '10 AM works great. My driver is in Chicago already, he can be there first thing.'),
    ('cl-sched-001', '2026-04-07T09:26:30', 'transcript_chunk', 'agent', 'You''re confirmed for 10:00 AM pickup at Acme Chicago Distribution Center, April 8th. Confirmation number APT-A1B2C3D4.');

-- Appointments
INSERT INTO appointments (id, load_id, facility_id, type, scheduled_at, confirmation_number, status)
VALUES
    ('apt-chi-001', 'ld-chi-dal-001', 'fc-chicago-001', 'pickup', '2026-04-08T10:00:00', 'APT-A1B2C3D4', 'confirmed');

-- Evals (post-call quality scores)
INSERT INTO evals (id, call_id, data_accuracy, task_completion, negotiation_quality, communication, autonomy, composite_score, llm_reasoning)
VALUES
    ('eval-001', 'cl-sales-001', 95, 100, 82, 88, 95, 92.3, 'Agent correctly verified MC number, matched appropriate load by equipment and lane, and negotiated within rate authority. Final rate of $2.55/mi is above floor of $2.40/mi. Smooth handoff to scheduling. Strong overall performance.'),
    ('eval-002', 'cl-sales-002', 90, 50, 65, 85, 90, 74.5, 'Agent verified carrier and presented load correctly. Negotiation failed — carrier''s ask of $4.00/mi was far above ceiling. Agent appropriately offered best-and-final but could not close. Task incomplete but handled professionally.'),
    ('eval-003', 'cl-sched-001', 100, 100, 50, 92, 100, 88.8, 'Agent efficiently scheduled pickup appointment with correct facility and time slot. Confirmation number provided. No negotiation component applicable. Clear communication throughout.'),
    ('eval-004', 'cl-check-001', 85, 100, 50, 80, 100, 82.5, 'Agent obtained location update, ETA, and reefer temperature status. All key data points captured. No negotiation applicable. Communication was efficient and professional.');
