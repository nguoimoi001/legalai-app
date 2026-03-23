import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../core/theme/app_theme.dart';
import '../../services/api_service.dart';
import '../../providers/progress_provider.dart';
import '../../widgets/common/recent_contracts_list.dart';
import '../../widgets/common/contract_progress_card.dart';

class HistoryScreen extends ConsumerStatefulWidget {
  const HistoryScreen({super.key});

  @override
  ConsumerState<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends ConsumerState<HistoryScreen> {
  List<dynamic> _contracts = [];
  List<dynamic> _filteredContracts = [];
  bool _isLoading = true;
  bool _isLoadingMore = false;
  bool _hasMore = true;
  String? _error;
  final TextEditingController _searchController = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  String _sortBy = 'date_desc';
  String _filterRisk = 'all';
  
  static const int _pageSize = 20;

  @override
  void initState() {
    super.initState();
    _loadContracts();
    _scrollController.addListener(_onScroll);
  }

  @override
  void dispose() {
    _searchController.dispose();
    _scrollController.removeListener(_onScroll);
    _scrollController.dispose();
    super.dispose();
  }

  void _onScroll() {
    if (!_scrollController.hasClients) return;
    final maxScroll = _scrollController.position.maxScrollExtent;
    final currentScroll = _scrollController.position.pixels;
    // Load more when 80% scrolled
    if (currentScroll >= maxScroll * 0.8) {
      _loadMore();
    }
  }

  Future<void> _loadContracts() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final contracts = await apiService.getContracts(skip: 0, limit: _pageSize);
      setState(() {
        _contracts = contracts;
        _hasMore = contracts.length >= _pageSize;
        _isLoading = false;
      });
      _applySortAndFilter();
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  Future<void> _loadMore() async {
    if (_isLoadingMore || !_hasMore || _searchController.text.isNotEmpty) return;

    setState(() => _isLoadingMore = true);

    try {
      final moreContracts = await apiService.getContracts(
        skip: _contracts.length,
        limit: _pageSize,
      );
      setState(() {
        _contracts.addAll(moreContracts);
        _hasMore = moreContracts.length >= _pageSize;
        _isLoadingMore = false;
      });
      _applySortAndFilter();
    } catch (e) {
      setState(() => _isLoadingMore = false);
    }
  }

  Future<void> _deleteContract(String contractId, String fileName) async {
    try {
      await apiService.deleteContract(contractId);
      
      setState(() {
        _contracts.removeWhere((c) => c['id'] == contractId);
        _filteredContracts.removeWhere((c) => c['id'] == contractId);
      });

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Row(
              children: [
                const Icon(Icons.check_circle, color: Colors.white, size: 20),
                const SizedBox(width: 8),
                Expanded(
                  child: Text('Đã xóa "$fileName"'),
                ),
              ],
            ),
            backgroundColor: Colors.green[700],
            behavior: SnackBarBehavior.floating,
            duration: const Duration(seconds: 3),
          ),
        );
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Row(
              children: [
                const Icon(Icons.error_outline, color: Colors.white, size: 20),
                const SizedBox(width: 8),
                Expanded(
                  child: Text('Lỗi xóa: ${e.toString().replaceAll('Exception: ', '')}'),
                ),
              ],
            ),
            backgroundColor: Colors.red[700],
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    }
  }

  void _onSearch(String query) {
    _applySortAndFilter();
  }

  void _applySortAndFilter() {
    List<dynamic> result = List.from(_contracts);
    
    // Apply search
    final query = _searchController.text.toLowerCase();
    if (query.isNotEmpty) {
      result = result.where((contract) {
        final fileName = (contract['file_name'] ?? '').toString().toLowerCase();
        return fileName.contains(query);
      }).toList();
    }
    
    // Apply filter
    if (_filterRisk != 'all') {
      result = result.where((contract) {
        final high = contract['risk_high_count'] ?? 0;
        final medium = contract['risk_medium_count'] ?? 0;
        if (_filterRisk == 'high') return high > 0;
        if (_filterRisk == 'medium') return high == 0 && medium > 0;
        if (_filterRisk == 'low') return high == 0 && medium == 0;
        return true;
      }).toList();
    }
    
    // Apply sort
    result.sort((a, b) {
      switch (_sortBy) {
        case 'date_desc':
          return (b['uploaded_at'] ?? '').compareTo(a['uploaded_at'] ?? '');
        case 'date_asc':
          return (a['uploaded_at'] ?? '').compareTo(b['uploaded_at'] ?? '');
        case 'name_asc':
          return (a['file_name'] ?? '').compareTo(b['file_name'] ?? '');
        case 'name_desc':
          return (b['file_name'] ?? '').compareTo(a['file_name'] ?? '');
        default:
          return 0;
      }
    });
    
    setState(() {
      _filteredContracts = result;
    });
  }

  void _showFilterDialog() {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Lọc theo rủi ro'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            RadioListTile<String>(
              title: const Text('Tất cả'),
              value: 'all',
              groupValue: _filterRisk,
              onChanged: (value) {
                setState(() => _filterRisk = value!);
                Navigator.pop(context);
                _applySortAndFilter();
              },
            ),
            RadioListTile<String>(
              title: Row(
                children: [
                  Container(
                    width: 12, height: 12,
                    decoration: BoxDecoration(color: AppTheme.riskHigh, shape: BoxShape.circle),
                  ),
                  const SizedBox(width: 8),
                  const Text('Rủi ro cao'),
                ],
              ),
              value: 'high',
              groupValue: _filterRisk,
              onChanged: (value) {
                setState(() => _filterRisk = value!);
                Navigator.pop(context);
                _applySortAndFilter();
              },
            ),
            RadioListTile<String>(
              title: Row(
                children: [
                  Container(
                    width: 12, height: 12,
                    decoration: BoxDecoration(color: AppTheme.riskMedium, shape: BoxShape.circle),
                  ),
                  const SizedBox(width: 8),
                  const Text('Trung bình'),
                ],
              ),
              value: 'medium',
              groupValue: _filterRisk,
              onChanged: (value) {
                setState(() => _filterRisk = value!);
                Navigator.pop(context);
                _applySortAndFilter();
              },
            ),
            RadioListTile<String>(
              title: Row(
                children: [
                  Container(
                    width: 12, height: 12,
                    decoration: BoxDecoration(color: AppTheme.riskLow, shape: BoxShape.circle),
                  ),
                  const SizedBox(width: 8),
                  const Text('An toàn'),
                ],
              ),
              value: 'low',
              groupValue: _filterRisk,
              onChanged: (value) {
                setState(() => _filterRisk = value!);
                Navigator.pop(context);
                _applySortAndFilter();
              },
            ),
          ],
        ),
      ),
    );
  }

  void _showSortDialog() {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Sắp xếp'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            RadioListTile<String>(
              title: const Text('Mới nhất'),
              value: 'date_desc',
              groupValue: _sortBy,
              onChanged: (value) {
                setState(() => _sortBy = value!);
                Navigator.pop(context);
                _applySortAndFilter();
              },
            ),
            RadioListTile<String>(
              title: const Text('Cũ nhất'),
              value: 'date_asc',
              groupValue: _sortBy,
              onChanged: (value) {
                setState(() => _sortBy = value!);
                Navigator.pop(context);
                _applySortAndFilter();
              },
            ),
            RadioListTile<String>(
              title: const Text('Tên A-Z'),
              value: 'name_asc',
              groupValue: _sortBy,
              onChanged: (value) {
                setState(() => _sortBy = value!);
                Navigator.pop(context);
                _applySortAndFilter();
              },
            ),
            RadioListTile<String>(
              title: const Text('Tên Z-A'),
              value: 'name_desc',
              groupValue: _sortBy,
              onChanged: (value) {
                setState(() => _sortBy = value!);
                Navigator.pop(context);
                _applySortAndFilter();
              },
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final progressState = ref.watch(progressProvider);
    final activeContracts = progressState.activeContracts;
    
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // Header
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Lịch sử phân tích',
                    style: Theme.of(context).textTheme.displaySmall,
                  ),
                  const SizedBox(height: 4),
                  Text(
                    'Xem lại các hợp đồng đã phân tích (${_contracts.length} hợp đồng${_hasMore ? '+' : ''})',
                    style: Theme.of(context).textTheme.bodyMedium,
                  ),
                ],
              ),
            ),
            Row(
              children: [
                OutlinedButton.icon(
                  onPressed: _showFilterDialog,
                  icon: const Icon(Icons.filter_list),
                  label: Text(_filterRisk == 'all' ? 'Lọc' : 'Đang lọc'),
                  style: _filterRisk != 'all'
                      ? OutlinedButton.styleFrom(
                          backgroundColor: AppTheme.primaryColor.withOpacity(0.1),
                        )
                      : null,
                ),
                const SizedBox(width: 12),
                OutlinedButton.icon(
                  onPressed: _showSortDialog,
                  icon: const Icon(Icons.sort),
                  label: const Text('Sắp xếp'),
                ),
                const SizedBox(width: 12),
                IconButton(
                  icon: const Icon(Icons.refresh),
                  onPressed: _loadContracts,
                  tooltip: 'Làm mới',
                ),
              ],
            ),
          ],
        ),
        
        const SizedBox(height: 24),
        
        // Search
        TextField(
          controller: _searchController,
          decoration: InputDecoration(
            hintText: 'Tìm kiếm hợp đồng...',
            prefixIcon: const Icon(Icons.search),
            suffixIcon: _searchController.text.isNotEmpty
                ? IconButton(
                    icon: const Icon(Icons.clear),
                    onPressed: () {
                      _searchController.clear();
                      _onSearch('');
                    },
                  )
                : null,
          ),
          onChanged: _onSearch,
        ),
        
        const SizedBox(height: 16),
        
        // Processing contracts section
        if (activeContracts.isNotEmpty) ...[
          Text(
            'Đang phân tích (${activeContracts.length})',
            style: Theme.of(context).textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.w600,
                ),
          ),
          const SizedBox(height: 12),
          ...activeContracts.map((contract) => 
            ContractProgressCard(contractId: contract.contractId)
          ),
          const SizedBox(height: 24),
          const Divider(),
          const SizedBox(height: 16),
        ],
        
        // Hint for long-press delete
        if (!_isLoading && _filteredContracts.isNotEmpty)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Row(
              children: [
                Icon(Icons.info_outline, size: 14, color: AppTheme.textTertiary),
                const SizedBox(width: 6),
                Text(
                  'Nhấn giữ vào hợp đồng để xóa',
                  style: TextStyle(
                    fontSize: 12,
                    color: AppTheme.textTertiary,
                    fontStyle: FontStyle.italic,
                  ),
                ),
              ],
            ),
          ),
        
        // Contracts List
        Expanded(
          child: Card(
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: _buildContent(),
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildContent() {
    if (_isLoading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_error != null) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.error_outline, size: 48, color: Colors.red),
            const SizedBox(height: 16),
            Text('Lỗi: $_error'),
            const SizedBox(height: 16),
            ElevatedButton(onPressed: _loadContracts, child: const Text('Thử lại')),
          ],
        ),
      );
    }

    if (_filteredContracts.isEmpty) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.inbox_outlined, size: 64, color: AppTheme.textTertiary),
            const SizedBox(height: 16),
            Text(
              _searchController.text.isNotEmpty
                  ? 'Không tìm thấy hợp đồng phù hợp'
                  : 'Chưa có hợp đồng nào được phân tích',
              style: Theme.of(context).textTheme.bodyLarge,
            ),
          ],
        ),
      );
    }

    return RecentContractsList(
      contracts: _filteredContracts,
      isScrollable: true,
      scrollController: _scrollController,
      onDeleteContract: _deleteContract,
      isLoadingMore: _isLoadingMore,
      hasMore: _hasMore && _searchController.text.isEmpty,
    );
  }
}
