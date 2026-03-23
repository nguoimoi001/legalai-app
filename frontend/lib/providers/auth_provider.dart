import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'dart:convert';
import '../models/user_model.dart';
import '../services/api_service.dart';

// Auth State
class AuthState {
  final UserModel? user;
  final String? token;
  final bool isLoading;
  final String? error;

  AuthState({
    this.user,
    this.token,
    this.isLoading = false,
    this.error,
  });

  bool get isAuthenticated => user != null && token != null;

  AuthState copyWith({
    UserModel? user,
    String? token,
    bool? isLoading,
    String? error,
  }) {
    return AuthState(
      user: user ?? this.user,
      token: token ?? this.token,
      isLoading: isLoading ?? this.isLoading,
      error: error,
    );
  }
}

// Auth Notifier
class AuthNotifier extends StateNotifier<AuthState> {
  bool _isInitialized = false;
  
  AuthNotifier() : super(AuthState(isLoading: true)) {
    _loadStoredAuth();
  }

  bool get isInitialized => _isInitialized;

  // Load stored authentication
  Future<void> _loadStoredAuth() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final token = prefs.getString('auth_token');
      final userJson = prefs.getString('user_data');

      if (token != null && userJson != null) {
        // Set token in API service
        apiService.setToken(token);
        
        // Load user data
        final userData = jsonDecode(userJson);
        final user = UserModel(
          id: userData['id'],
          email: userData['email'],
          fullName: userData['full_name'],
          role: _parseRole(userData['role']),
          department: userData['department'],
          phone: userData['phone'],
          createdAt: DateTime.parse(userData['created_at']),
          lastLogin: userData['last_login'] != null ? DateTime.parse(userData['last_login']) : null,
        );
        
        state = state.copyWith(
          token: token,
          user: user,
          isLoading: false,
        );
      } else {
        state = state.copyWith(isLoading: false);
      }
    } catch (e) {
      print('Error loading stored auth: $e');
      state = state.copyWith(isLoading: false);
    } finally {
      _isInitialized = true;
    }
  }

  // Save last route
  Future<void> saveLastRoute(String route) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('last_route', route);
    } catch (e) {
      print('Error saving last route: $e');
    }
  }

  // Get last route
  Future<String?> getLastRoute() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      return prefs.getString('last_route');
    } catch (e) {
      print('Error getting last route: $e');
      return null;
    }
  }

  // Login
  Future<bool> login(String email, String password) async {
    state = state.copyWith(isLoading: true, error: null);

    try {
      // Validate inputs
      if (email.isEmpty || password.isEmpty) {
        state = state.copyWith(
          isLoading: false,
          error: 'Email và mật khẩu không được để trống',
        );
        return false;
      }

      // Call login API
      final response = await apiService.post(
        '/api/auth/login',
        body: {
          'email': email,
          'password': password,
        },
        includeAuth: false,
      );

      final token = response['access_token'];
      
      // Set token in API service
      apiService.setToken(token);
      
      // Get user info
      final userResponse = await apiService.getCurrentUser();
      
      final user = UserModel(
        id: userResponse['id'],
        email: userResponse['email'],
        fullName: userResponse['full_name'],
        role: _parseRole(userResponse['role']),
        department: userResponse['department'],
        phone: userResponse['phone'],
        createdAt: DateTime.parse(userResponse['created_at']),
        lastLogin: userResponse['last_login'] != null ? DateTime.parse(userResponse['last_login']) : null,
      );

      // Store in SharedPreferences
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('auth_token', token);
      await prefs.setString('user_data', jsonEncode({
        'id': user.id,
        'email': user.email,
        'full_name': user.fullName,
        'role': user.role.name,
        'department': user.department,
        'phone': user.phone,
        'created_at': user.createdAt.toIso8601String(),
        'last_login': user.lastLogin?.toIso8601String(),
      }));

      state = state.copyWith(
        user: user,
        token: token,
        isLoading: false,
      );

      return true;
    } catch (e) {
      state = state.copyWith(
        isLoading: false,
        error: 'Đăng nhập thất bại: ${e.toString()}',
      );
      return false;
    }
  }

  // Register
  Future<bool> register({
    required String email,
    required String password,
    required String fullName,
    required String confirmPassword,
    String? phone,
  }) async {
    state = state.copyWith(isLoading: true, error: null);

    try {
      // Validate inputs
      if (email.isEmpty || password.isEmpty || fullName.isEmpty) {
        state = state.copyWith(
          isLoading: false,
          error: 'Vui lòng điền đầy đủ thông tin',
        );
        return false;
      }

      if (!_isValidEmail(email)) {
        state = state.copyWith(
          isLoading: false,
          error: 'Email không hợp lệ',
        );
        return false;
      }

      if (password.length < 6) {
        state = state.copyWith(
          isLoading: false,
          error: 'Mật khẩu phải có ít nhất 6 ký tự',
        );
        return false;
      }

      if (password != confirmPassword) {
        state = state.copyWith(
          isLoading: false,
          error: 'Mật khẩu xác nhận không khớp',
        );
        return false;
      }

      // Call real API
      final response = await apiService.postForm('/api/auth/register', {
        'email': email,
        'password': password,
        'full_name': fullName,
        if (phone != null && phone.isNotEmpty) 'phone': phone,
      });

      final token = response['access_token'] as String;

      // Store token
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('auth_token', token);
      await prefs.setString('user_email', email);

      // Set token in API service
      apiService.setToken(token);

      // Fetch user info
      final userInfo = await apiService.getCurrentUser();
      final user = UserModel.fromJson(userInfo);

      state = state.copyWith(
        user: user,
        token: token,
        isLoading: false,
      );

      return true;
    } catch (e) {
      state = state.copyWith(
        isLoading: false,
        error: e.toString().replaceAll('Exception: ', ''),
      );
      return false;
    }
  }

  // Logout
  Future<void> logout() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('auth_token');
    await prefs.remove('user_data');
    await prefs.remove('last_route');
    
    // Clear token from API service
    apiService.clearToken();

    state = AuthState();
  }
  
  // Parse role from string
  UserRole _parseRole(String role) {
    switch (role.toLowerCase()) {
      case 'admin':
        return UserRole.admin;
      case 'legal_counsel':
        return UserRole.legalCounsel;
      case 'hr_manager':
        return UserRole.hrManager;
      case 'viewer':
      default:
        return UserRole.viewer;
    }
  }

  // Clear error
  void clearError() {
    state = state.copyWith(error: null);
  }

  // Email validation
  bool _isValidEmail(String email) {
    return RegExp(r'^[\w-\.]+@([\w-]+\.)+[\w-]{2,4}$').hasMatch(email);
  }
}

// Provider
final authProvider = StateNotifierProvider<AuthNotifier, AuthState>((ref) {
  return AuthNotifier();
});
