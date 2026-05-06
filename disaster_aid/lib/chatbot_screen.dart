import 'package:flutter/material.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;

class ChatbotScreen extends StatefulWidget {
  const ChatbotScreen({super.key});

  @override
  State<ChatbotScreen> createState() => _ChatbotScreenState();
}

class _ChatbotScreenState extends State<ChatbotScreen> {
  List<String> _options = [];
  String _message = '';
  bool _isLeaf = false;
  bool _isLoading = true;
  List<String> _path = [];

  final String baseUrl = 'http://10.0.2.2:8000';

  @override
  void initState() {
    super.initState();
    _loadMenu();
  }

  Future<void> _loadMenu() async {
    setState(() => _isLoading = true);
    try {
      final response = await http.get(Uri.parse('$baseUrl/chatbot/menu'));
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() {
          _message = data['message'];
          _options = List<String>.from(data['options']);
          _isLeaf = false;
        });
      }
    } catch (e) {
      // keep loading
    } finally {
      setState(() => _isLoading = false);
    }
  }

  Future<void> _selectOption(String option) async {
    setState(() => _isLoading = true);
    _path.add(option);
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/chatbot/respond'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'option_path': _path}),
      );
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() {
          _message = data['message'];
          _options = List<String>.from(data['options']);
          _isLeaf = data['is_leaf'];
        });
      }
    } catch (e) {
      _path.removeLast();
    } finally {
      setState(() => _isLoading = false);
    }
  }

  void _goBack() {
    if (_path.isEmpty) return;
    _path.removeLast();
    if (_path.isEmpty) {
      _loadMenu();
    } else {
      final last = _path.removeLast();
      _selectOption(last);
    }
  }

  void _resetMenu() {
    _path.clear();
    _loadMenu();
  }

  @override
  Widget build(BuildContext context) {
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
                  colors: [Color(0xFF1A1A2E), Color(0xFF16213E), Color(0xFF0F3460)],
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
                      Container(
                        width: 36, height: 36,
                        decoration: BoxDecoration(
                          gradient: const LinearGradient(colors: [Color(0xFF1565C0), Color(0xFF42A5F5)]),
                          borderRadius: BorderRadius.circular(50),
                        ),
                        child: const Center(child: Text('🤖', style: TextStyle(fontSize: 18))),
                      ),
                      const SizedBox(height: 8),
                      const Text('Disaster Assistant',
                          style: TextStyle(fontSize: 28, fontWeight: FontWeight.w900, color: Colors.white)),
                      const SizedBox(height: 4),
                      const Text('AI powered help center',
                          style: TextStyle(fontSize: 12, color: Colors.white60, fontWeight: FontWeight.w600)),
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
                if (_isLoading)
                  const Center(
                    child: Padding(
                      padding: EdgeInsets.all(40),
                      child: CircularProgressIndicator(color: Color(0xFF1565C0)),
                    ),
                  ),

                if (!_isLoading)
                  Container(
                    padding: const EdgeInsets.all(16),
                    decoration: const BoxDecoration(
                      color: Color(0xFFF1F5F9),
                      borderRadius: BorderRadius.only(
                        topRight: Radius.circular(18),
                        bottomLeft: Radius.circular(4),
                        bottomRight: Radius.circular(18),
                        topLeft: Radius.circular(18),
                      ),
                    ),
                    child: Text(_message,
                        style: const TextStyle(fontSize: 13, color: Color(0xFF1A1A2E), fontWeight: FontWeight.w600, height: 1.5)),
                  ),

                if (!_isLoading) const SizedBox(height: 14),

                if (!_isLoading && !_isLeaf)
                  ...(_options.map((opt) => Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: GestureDetector(
                      onTap: () => _selectOption(opt),
                      child: Container(
                        padding: const EdgeInsets.all(14),
                        decoration: BoxDecoration(
                          color: Colors.white,
                          borderRadius: BorderRadius.circular(14),
                          border: Border.all(color: const Color(0xFFE5E7EB), width: 1.5),
                        ),
                        child: Row(
                          children: [
                            const Text('📌', style: TextStyle(fontSize: 16)),
                            const SizedBox(width: 10),
                            Expanded(child: Text(opt,
                                style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w700, color: Color(0xFF1A1A2E)))),
                            const Icon(Icons.arrow_forward_ios_rounded, size: 14, color: Color(0xFF9CA3AF)),
                          ],
                        ),
                      ),
                    ),
                  ))),

                if (!_isLoading && _isLeaf)
                  Container(
                    padding: const EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: const Color(0xFFE3F2FD),
                      borderRadius: BorderRadius.circular(14),
                      border: Border.all(color: const Color(0xFF90CAF9), width: 1.5),
                    ),
                    child: Text(_message,
                        style: const TextStyle(fontSize: 13, color: Color(0xFF0D47A1), fontWeight: FontWeight.w600, height: 1.6)),
                  ),

                const SizedBox(height: 16),

                if (!_isLoading)
                  Row(
                    children: [
                      if (_path.isNotEmpty) ...[
                        Expanded(
                          child: GestureDetector(
                            onTap: _goBack,
                            child: Container(
                              padding: const EdgeInsets.symmetric(vertical: 12),
                              decoration: BoxDecoration(
                                color: const Color(0xFFF1F5F9),
                                borderRadius: BorderRadius.circular(12),
                              ),
                              child: const Center(
                                child: Text('‹ Back',
                                    style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700, color: Color(0xFF6B7280))),
                              ),
                            ),
                          ),
                        ),
                        const SizedBox(width: 8),
                      ],
                      Expanded(
                        child: GestureDetector(
                          onTap: _resetMenu,
                          child: Container(
                            padding: const EdgeInsets.symmetric(vertical: 12),
                            decoration: BoxDecoration(
                              color: const Color(0xFFF1F5F9),
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: const Center(
                              child: Text('🏠 Main Menu',
                                  style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700, color: Color(0xFF6B7280))),
                            ),
                          ),
                        ),
                      ),
                    ],
                  ),
                const SizedBox(height: 24),
              ]),
            ),
          ),
        ],
      ),
    );
  }
}
