enum UserRole {
  admin,
  legalCounsel,
  hrManager,
  viewer,
}

class UserModel {
  final String id;
  final String email;
  final String fullName;
  final UserRole role;
  final String? avatar;
  final String? phone;
  final String? department;
  final DateTime createdAt;
  final DateTime? lastLogin;

  UserModel({
    required this.id,
    required this.email,
    required this.fullName,
    required this.role,
    this.avatar,
    this.phone,
    this.department,
    required this.createdAt,
    this.lastLogin,
  });

  factory UserModel.fromJson(Map<String, dynamic> json) {
    return UserModel(
      id: json['id'] ?? '',
      email: json['email'] ?? '',
      fullName: json['fullName'] ?? json['full_name'] ?? '',
      role: _parseRole(json['role']),
      avatar: json['avatar'],
      phone: json['phone'],
      department: json['department'],
      createdAt: DateTime.parse(json['createdAt'] ?? json['created_at'] ?? DateTime.now().toIso8601String()),
      lastLogin: json['lastLogin'] != null 
          ? DateTime.parse(json['lastLogin']) 
          : (json['last_login'] != null ? DateTime.parse(json['last_login']) : null),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'email': email,
      'fullName': fullName,
      'role': role.name,
      'avatar': avatar,
      'phone': phone,
      'department': department,
      'createdAt': createdAt.toIso8601String(),
      'lastLogin': lastLogin?.toIso8601String(),
    };
  }

  static UserRole _parseRole(String? role) {
    switch (role?.toLowerCase()) {
      case 'admin':
        return UserRole.admin;
      case 'legal_counsel':
      case 'legalcounsel':
        return UserRole.legalCounsel;
      case 'hr_manager':
      case 'hrmanager':
        return UserRole.hrManager;
      case 'viewer':
      default:
        return UserRole.viewer;
    }
  }

  String get roleDisplayName {
    switch (role) {
      case UserRole.admin:
        return 'Quản trị viên';
      case UserRole.legalCounsel:
        return 'Luật sư';
      case UserRole.hrManager:
        return 'Quản lý HR';
      case UserRole.viewer:
        return 'Người xem';
    }
  }
}

class AuthResponse {
  final String accessToken;
  final String refreshToken;
  final UserModel user;

  AuthResponse({
    required this.accessToken,
    required this.refreshToken,
    required this.user,
  });

  factory AuthResponse.fromJson(Map<String, dynamic> json) {
    return AuthResponse(
      accessToken: json['accessToken'] ?? json['access_token'] ?? '',
      refreshToken: json['refreshToken'] ?? json['refresh_token'] ?? '',
      user: UserModel.fromJson(json['user'] ?? {}),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'accessToken': accessToken,
      'refreshToken': refreshToken,
      'user': user.toJson(),
    };
  }
}
