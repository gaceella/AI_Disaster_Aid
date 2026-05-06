import 'package:flutter/material.dart';
import 'chatbot_screen.dart';
import 'sos_screen.dart';
import 'region_screen.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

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
                  colors: [Color(0xFF0D1B2A), Color(0xFF1B263B), Color(0xFF0F3460)],
                ),
                borderRadius: BorderRadius.only(
                  bottomLeft: Radius.circular(32),
                  bottomRight: Radius.circular(32),
                ),
              ),
              child: SafeArea(
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(24, 20, 24, 32),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
                        decoration: BoxDecoration(
                          color: Colors.white.withOpacity(0.15),
                          borderRadius: BorderRadius.circular(100),
                        ),
                        child: const Text('AI POWERED',
                            style: TextStyle(fontSize: 11, color: Colors.white, fontWeight: FontWeight.w800, letterSpacing: 2)),
                      ),
                      const SizedBox(height: 14),
                      const Text('Disaster\nPredictor',
                          style: TextStyle(fontSize: 42, fontWeight: FontWeight.w900, color: Colors.white, height: 1.1)),
                      const SizedBox(height: 8),
                      const Text('Your AI safety companion',
                          style: TextStyle(fontSize: 14, color: Colors.white60, fontWeight: FontWeight.w600)),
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
                const Text('SELECT A SERVICE',
                    style: TextStyle(fontSize: 12, fontWeight: FontWeight.w800, color: Color(0xFF9CA3AF), letterSpacing: 1.5)),
                const SizedBox(height: 14),
                _serviceCard(context, emoji: '🤖', title: 'Disaster Assistant',
                    subtitle: 'AI powered chatbot help center',
                    colors: [Color(0xFF0D47A1), Color(0xFF1976D2)],
                    onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const ChatbotScreen()))),
                const SizedBox(height: 12),
                _serviceCard(context, emoji: '📍', title: 'Region Prediction',
                    subtitle: 'Select your area for risk alerts',
                    colors: [Color(0xFF0F6E56), Color(0xFF1D9E75)],
                    onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const RegionScreen()))),
                const SizedBox(height: 12),
                _serviceCard(context, emoji: '🆘', title: 'SOS Emergency',
                    subtitle: 'Rescue & emergency contacts',
                    colors: [Color(0xFF7F0000), Color(0xFFC62828)],
                    onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const SosScreen()))),
                const SizedBox(height: 20),
              ]),
            ),
          ),
        ],
      ),
    );
  }

  Widget _serviceCard(BuildContext context, {
    required String emoji, required String title, required String subtitle,
    required List<Color> colors, required VoidCallback onTap,
  }) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.all(20),
        decoration: BoxDecoration(
          gradient: LinearGradient(colors: colors, begin: Alignment.topLeft, end: Alignment.bottomRight),
          borderRadius: BorderRadius.circular(24),
          boxShadow: [BoxShadow(color: colors[0].withOpacity(0.3), blurRadius: 16, offset: const Offset(0, 6))],
        ),
        child: Row(
          children: [
            Text(emoji, style: const TextStyle(fontSize: 44)),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(title, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w900, color: Colors.white)),
                  const SizedBox(height: 4),
                  Text(subtitle, style: TextStyle(fontSize: 12, color: Colors.white.withOpacity(0.75), fontWeight: FontWeight.w600)),
                ],
              ),
            ),
            const Icon(Icons.arrow_forward_ios_rounded, color: Colors.white54, size: 18),
          ],
        ),
      ),
    );
  }
}
