"""
Tests for tai.economic module - Economic data providers.

Tests for FRED, BLS, FOMC, and Treasury providers.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
from datetime import datetime

from tests.conftest import skip_without_fred


class TestEconomicProviderABC:
    """Tests for EconomicProvider abstract base class."""
    
    def test_economic_provider_import(self):
        """Test EconomicProvider can be imported."""
        from tai.economic.abc import EconomicProvider
        
        assert EconomicProvider is not None
    
    def test_economic_provider_is_abstract(self):
        """Test that EconomicProvider cannot be instantiated directly."""
        from tai.economic.abc import EconomicProvider
        
        with pytest.raises(TypeError):
            EconomicProvider()
    
    def test_economic_provider_implementation(self, mock_economic_series):
        """Test that EconomicProvider can be subclassed."""
        from tai.economic.abc import EconomicProvider
        
        class TestEconomic(EconomicProvider):
            @property
            def name(self) -> str:
                return 'test_economic'
            
            def is_authenticated(self) -> bool:
                return True
            
            def get_series(self, series_id, start=None, end=None):
                return mock_economic_series
            
            def get_latest(self, series_id):
                return mock_economic_series.iloc[-1]
        
        provider = TestEconomic()
        
        assert provider.name == 'test_economic'
        
        series = provider.get_series('test')
        assert len(series) == 24
        
        latest = provider.get_latest('test')
        assert latest == 2.9
    
    def test_economic_provider_search_default(self, mock_economic_series):
        """Test EconomicProvider search raises NotImplementedError by default."""
        from tai.economic.abc import EconomicProvider
        
        class MinimalEconomic(EconomicProvider):
            @property
            def name(self):
                return 'minimal'
            
            def is_authenticated(self):
                return True
            
            def get_series(self, series_id, start=None, end=None):
                return mock_economic_series
            
            def get_latest(self, series_id):
                return 0
        
        provider = MinimalEconomic()
        
        with pytest.raises(NotImplementedError):
            provider.search('gdp')


class TestFredProvider:
    """Tests for Fred economic data provider."""
    
    def test_fred_import(self):
        """Test Fred can be imported."""
        from tai.economic.fred import Fred
        
        assert Fred is not None
    
    def test_fred_name(self):
        """Test Fred name property."""
        from tai.economic.fred import Fred
        
        with patch.object(Fred, '__init__', lambda self: None):
            fred = Fred()
            fred._api_key = 'test'
            fred._client = None
            assert fred.name == 'fred'
    
    def test_fred_series_codes(self):
        """Test Fred has predefined series codes."""
        from tai.economic.fred import Fred
        
        assert 'gdp' in Fred.SERIES_CODES
        assert 'cpi' in Fred.SERIES_CODES
        assert 'unemployment_rate' in Fred.SERIES_CODES
    
    @patch('tai.economic.fred.ConfigLoader')
    def test_fred_init(self, mock_config):
        """Test Fred initialization."""
        from tai.economic.fred import Fred
        
        mock_config.return_value.get_config.return_value = 'test-api-key'
        
        fred = Fred()
        
        assert fred._api_key == 'test-api-key'
    
    @patch('tai.economic.fred.ConfigLoader')
    def test_fred_is_authenticated(self, mock_config):
        """Test Fred is_authenticated method."""
        from tai.economic.fred import Fred
        
        mock_config.return_value.get_config.return_value = 'test-key'
        fred = Fred()
        
        assert fred.is_authenticated() is True
        
        mock_config.return_value.get_config.return_value = None
        fred2 = Fred()
        
        assert fred2.is_authenticated() is False
    
    @patch('tai.economic.fred.ConfigLoader')
    def test_fred_resolve_series_id(self, mock_config):
        """Test Fred series ID resolution."""
        from tai.economic.fred import Fred
        
        mock_config.return_value.get_config.return_value = 'test-key'
        fred = Fred()
        
        assert fred._resolve_series_id('gdp') == 'GDP'
        assert fred._resolve_series_id('cpi') == 'CPIAUCSL'
        assert fred._resolve_series_id('CUSTOM123') == 'CUSTOM123'
    
    @patch('tai.economic.fred.ConfigLoader')
    @patch('tai.economic.fred.FredAPI')
    def test_fred_get_series(self, mock_fred_api, mock_config, mock_economic_series):
        """Test Fred get_series method."""
        from tai.economic.fred import Fred
        
        mock_config.return_value.get_config.return_value = 'test-key'
        mock_fred_api.return_value.get_series.return_value = mock_economic_series
        
        fred = Fred()
        result = fred.get_series('gdp')
        
        assert isinstance(result, pd.Series)
    
    @patch('tai.economic.fred.ConfigLoader')
    @patch('tai.economic.fred.FredAPI')
    def test_fred_get_latest(self, mock_fred_api, mock_config, mock_economic_series):
        """Test Fred get_latest method."""
        from tai.economic.fred import Fred
        
        mock_config.return_value.get_config.return_value = 'test-key'
        mock_fred_api.return_value.get_series_latest_release.return_value = mock_economic_series
        
        fred = Fred()
        result = fred.get_latest('gdp')
        
        assert result == mock_economic_series.iloc[-1]
    
    @patch('tai.economic.fred.ConfigLoader')
    @patch('tai.economic.fred.FredAPI')
    def test_fred_search(self, mock_fred_api, mock_config):
        """Test Fred search method."""
        from tai.economic.fred import Fred
        
        mock_config.return_value.get_config.return_value = 'test-key'
        mock_fred_api.return_value.search.return_value = pd.DataFrame({
            'id': ['GDP', 'GDPC1'],
            'title': ['Gross Domestic Product', 'Real GDP'],
        })
        
        fred = Fred()
        result = fred.search('gdp')
        
        assert isinstance(result, pd.DataFrame)


class TestBLSProvider:
    """Tests for BLS economic data provider."""
    
    def test_bls_import(self):
        """Test BLS can be imported."""
        from tai.economic.bls import BLS
        
        assert BLS is not None
    
    def test_bls_name(self):
        """Test BLS name property."""
        from tai.economic.bls import BLS
        
        with patch.object(BLS, '__init__', lambda self: None):
            bls = BLS()
            assert bls.name == 'bls'
    
    @patch('tai.economic.bls.ConfigLoader')
    def test_bls_init(self, mock_config):
        """Test BLS initialization."""
        from tai.economic.bls import BLS
        
        mock_config.return_value.get_config.return_value = 'test-key'
        
        bls = BLS()
        
        assert bls is not None


class TestFOMCProvider:
    """Tests for FOMC economic data provider."""
    
    def test_fomc_import(self):
        """Test FOMC can be imported."""
        from tai.economic.fomc import FOMC
        
        assert FOMC is not None
    
    def test_fomc_name(self):
        """Test FOMC name property."""
        from tai.economic.fomc import FOMC
        
        with patch.object(FOMC, '__init__', lambda self: None):
            fomc = FOMC()
            assert fomc.name == 'fomc'


class TestTreasuryProvider:
    """Tests for Treasury economic data provider."""
    
    def test_treasury_import(self):
        """Test Treasury can be imported."""
        from tai.economic.treasury import Treasury
        
        assert Treasury is not None
    
    def test_treasury_name(self):
        """Test Treasury name property."""
        from tai.economic.treasury import Treasury
        
        with patch.object(Treasury, '__init__', lambda self: None):
            treasury = Treasury()
            assert treasury.name == 'treasury'


class TestEconomicModuleExports:
    """Tests for economic module exports."""
    
    def test_economic_module_exports_provider(self):
        """Test economic module exports EconomicProvider."""
        from tai.economic import EconomicProvider
        
        assert EconomicProvider is not None
    
    def test_economic_module_exports_fred(self):
        """Test economic module exports Fred."""
        from tai.economic import Fred
        
        assert Fred is not None
    
    def test_economic_module_exports_bls(self):
        """Test economic module exports BLS."""
        from tai.economic import BLS
        
        assert BLS is not None
    
    def test_economic_module_exports_fomc(self):
        """Test economic module exports FOMC."""
        from tai.economic import FOMC
        
        assert FOMC is not None
    
    def test_economic_module_exports_treasury(self):
        """Test economic module exports Treasury."""
        from tai.economic import Treasury
        
        assert Treasury is not None


# ============ INTEGRATION TESTS (requires real credentials) ============

@skip_without_fred
class TestFredIntegration:
    """Integration tests for Fred (requires real API key)."""
    
    def test_fred_real_authentication(self):
        """Test real Fred authentication."""
        from tai.economic.fred import Fred
        
        fred = Fred()
        assert fred.is_authenticated() is True
    
    def test_fred_real_get_series_gdp(self):
        """Test getting real GDP data."""
        from tai.economic.fred import Fred
        
        fred = Fred()
        series = fred.get_series('gdp')
        
        assert isinstance(series, pd.Series)
        assert len(series) > 0
    
    def test_fred_real_get_series_cpi(self):
        """Test getting real CPI data."""
        from tai.economic.fred import Fred
        
        fred = Fred()
        series = fred.get_series('cpi')
        
        assert isinstance(series, pd.Series)
        assert len(series) > 0
    
    def test_fred_real_get_latest(self):
        """Test getting latest value."""
        from tai.economic.fred import Fred
        
        fred = Fred()
        latest = fred.get_latest('unemployment_rate')
        
        assert latest is not None
        assert isinstance(latest, (int, float))
    
    def test_fred_real_search(self):
        """Test searching FRED."""
        from tai.economic.fred import Fred
        
        fred = Fred()
        results = fred.search('consumer price index')
        
        assert isinstance(results, pd.DataFrame)
        assert len(results) > 0
