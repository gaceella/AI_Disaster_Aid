import 'package:flutter/material.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;

class RegionScreen extends StatefulWidget {
  const RegionScreen({super.key});

  @override
  State<RegionScreen> createState() => _RegionScreenState();
}

class _RegionScreenState extends State<RegionScreen> {
  String _selectedRegion = 'Karachi';
  String _selectedDisaster = 'flood';
  bool _isLoading = false;
  Map<String, dynamic>? _result;

  final List<String> _regions = [
    'Karachi', 'Lahore', 'Islamabad', 'Peshawar',
    'Quetta', 'Multan', 'Rawalpindi', 'Gilgit-Baltistan'
  ];

  final String baseUrl = 'http://10.0.2.2:8000';

  Future<void> _predict() async {
    setState(() => _isLoading = true);
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/region/predict'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'region': _selectedRegion,
          'disaster_type': _selectedDisaster,
        }),
      );
      if (response.statusCode == 200) {
        setState(() => _result = jsonDecode(response.body));
      }
    } catch (e) {
      // Demo mode
      final floodHigh = ['Karachi', 'Lahore', 'Multan'];
      final quakeHigh = ['Peshawar', 'Islamabad', 'Gilgit-Baltistan', 'Rawalpindi'];
      bool isHigh = _selectedDisaster == 'flood'
          ? floodHigh.contains(_selectedRegion)
          : quakeHigh.contains(_selectedRegion);
      setState(() => _result = {
        'risk_level': isHigh ? 'HIGH' : 'LOW',
        'message': isHigh
            ? '$_selectedRegion — High risk detected! Take precautions immediately.'
            : '$_selectedRegion — Conditions are stable. Low risk.',
        'alert': isHigh
            ? '$_selectedRegion mein ${_selectedDisaster == 'flood' ? 'flood' : 'earthquake'} ka khatra! Foran NDMA ki hidayaat follow karo. Emergency: 1122'
            : '$_selectedRegion mein abhi koi active alert nahi hai.',
      });
    } finally {
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final isHigh = _result?['risk_level'] == 'HIGH';

    return Scaffold(
      backgroundColor: const Color(0xFFF5F7FA),
      body: CustomScrollView(
        slivers: [
          SliverToBoxAdapter(
            child: Container(
              decoration: const BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                  colors: [Color(0xFF0F6E56), Color(0xFF1D9E75), Color(0xFF5DCAA5)],
                ),
                borderRadius: BorderRadius.only(
                  bottomLeft: Radius.circular(32),
                  bottomRight: Radius.circular(32),
                ),
              ),
              child: SafeArea(
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(24, 16, 24, 28),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      GestureDetector(
                        onTap: () => Navigator.pop(context),
                        child: Container(
                          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                          decoration: BoxDecoration(
                            color: Colors.white.withOpacity(0.2),
                            borderRadius: BorderRadius.circular(100),
                          ),
                          child: const Row(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              Icon(Icons.arrow_back_ios_new_rounded, color: Colors.white, size: 14),
                              SizedBox(width: 4),
                              Text('Back', style: TextStyle(color: Colors.white, fontWeight: FontWeight.w700, fontSize: 13)),
                            ],
                          ),
                        ),
                      ),
                      const SizedBox(height: 16),
                      const Text('Region Prediction',
                          style: TextStyle(fontSize: 32, fontWeight: FontWeight.w900, color: Colors.white)),
                      const SizedBox(height: 4),
                      const Text('Select your area for accurate results',
                          style: TextStyle(fontSize: 12, color: Colors.white70, fontWeight: FontWeight.w600)),
                    ],
                  ),
                ),
              ),
            ),
          ),
          SliverPadding(
            padding: const EdgeInsets.all(20),
            sliver: SliverList(
              delegate: SliverChildListDelegate([
                const SizedBox(height: 4),
                const Text('SELECT YOUR REGION',
                    style: TextStyle(fontSize: 11, fontWeight: FontWeight.w800, color: Color(0xFF9CA3AF), letterSpacing: 1.5)),
                const SizedBox(height: 8),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 16),
                  decoration: BoxDecoration(
                    color: Colors.white,
                    borderRadius: BorderRadius.circular(14),
                    border: Border.all(color: const Color(0xFFE5E7EB), width: 1.5),
                  ),
                  child: DropdownButtonHideUnderline(
                    child: DropdownButton<String>(
                      value: _selectedRegion,
                      isExpanded: true,
                      style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w700, color: Color(0xFF1A1A2E), fontFamily: 'Nunito'),
                      items: _regions.map((r) => DropdownMenuItem(value: r, child: Text(r))).toList(),
                      onChanged: (val) => setState(() => _selectedRegion = val!),
                    ),
                  ),
                ),
                const SizedBox(height: 16),
                const Text('DISASTER TYPE',
                    style: TextStyle(fontSize: 11, fontWeight: FontWeight.w800, color: Color(0xFF9CA3AF), letterSpacing: 1.5)),
                const SizedBox(height: 8),
                Row(
                  children: [
                    Expanded(
                      child: GestureDetector(
                        onTap: () => setState(() => _selectedDisaster = 'flood'),
                        child: Container(
                          padding: const EdgeInsets.symmetric(vertical: 12),
                          decoration: BoxDecoration(
                            color: _selectedDisaster == 'flood' ? const Color(0xFF1565C0) : const Color(0xFFF1F5F9),
                            borderRadius: BorderRadius.circular(12),
                          ),
                          child: Center(
                            child: Text('🌊 Flood',
                                style: TextStyle(fontSize: 13, fontWeight: FontWeight.w800,
                                    color: _selectedDisaster == 'flood' ? Colors.white : const Color(0xFF9CA3AF))),
                          ),
                        ),
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: GestureDetector(
                        onTap: () => setState(() => _selectedDisaster = 'quake'),
                        child: Container(
                          padding: const EdgeInsets.symmetric(vertical: 12),
                          decoration: BoxDecoration(
                            color: _selectedDisaster == 'quake' ? const Color(0xFFBF360C) : const Color(0xFFF1F5F9),
                            borderRadius: BorderRadius.circular(12),
                          ),
                          child: Center(
                            child: Text('🌍 Earthquake',
                                style: TextStyle(fontSize: 13, fontWeight: FontWeight.w800,
                                    color: _selectedDisaster == 'quake' ? Colors.white : const Color(0xFF9CA3AF))),
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 20),
                GestureDetector(
                  onTap: _isLoading ? null : _predict,
                  child: Container(
                    width: double.infinity,
                    padding: const EdgeInsets.symmetric(vertical: 18),
                    decoration: BoxDecoration(
                      gradient: const LinearGradient(colors: [Color(0xFF0F6E56), Color(0xFF1D9E75)]),
                      borderRadius: BorderRadius.circular(20),
                      boxShadow: [BoxShadow(color: const Color(0xFF0F6E56).withOpacity(0.4), blurRadius: 16, offset: const Offset(0, 6))],
                    ),
                    child: Center(
                      child: _isLoading
                          ? const CircularProgressIndicator(color: Colors.white, strokeWidth: 2.5)
                          : const Text('PREDICT FOR THIS REGION →',
                              style: TextStyle(fontSize: 16, fontWeight: FontWeight.w900, color: Colors.white, letterSpacing: 1)),
                    ),
                  ),
                ),
                if (_result != null) ...[
                  const SizedBox(height: 16),
                  Container(
                    padding: const EdgeInsets.all(18),
                    decoration: BoxDecoration(
                      color: isHigh ? const Color(0xFFFFEBEE) : const Color(0xFFE8F5E9),
                      borderRadius: BorderRadius.circular(16),
                      border: Border.all(color: isHigh ? const Color(0xFFEF5350) : const Color(0xFF66BB6A), width: 1.5),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(isHigh ? '⚠️ HIGH RISK' : '✅ LOW RISK',
                            style: TextStyle(fontSize: 22, fontWeight: FontWeight.w900,
                                color: isHigh ? const Color(0xFFC62828) : const Color(0xFF2E7D32))),
                        const SizedBox(height: 6),
                        Text(_result!['message'],
                            style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600,
                                color: isHigh ? const Color(0xFFB71C1C) : const Color(0xFF1B5E20), height: 1.5)),
                      ],
                    ),
                  ),
                  const SizedBox(height: 10),
                  Container(
                    padding: const EdgeInsets.all(18),
                    decoration: BoxDecoration(
                      color: isHigh ? const Color(0xFFFFF3E0) : const Color(0xFFE8F5E9),
                      borderRadius: BorderRadius.circular(16),
                      border: Border.all(color: isHigh ? const Color(0xFFFFB74D) : const Color(0xFF66BB6A), width: 1.5),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(isHigh ? '🔴 ACTIVE ALERT' : '🟢 NO ALERT',
                            style: TextStyle(fontSize: 14, fontWeight: FontWeight.w900,
                                color: isHigh ? const Color(0xFFE65100) : const Color(0xFF2E7D32))),
                        const SizedBox(height: 6),
                        Text(_result!['alert'],
                            style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600,
                                color: isHigh ? const Color(0xFFBF360C) : const Color(0xFF1B5E20), height: 1.5)),
                      ],
                    ),
                  ),
                ],
                const SizedBox(height: 24),
              ]),
            ),
          ),
        ],
      ),
    );
  }
}
