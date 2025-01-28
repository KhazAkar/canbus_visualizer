import pytest
import pyqtgraph as pg
from canbus_visualizer.can_ui import CANDataVisualizerApp
from canbus_visualizer.can_interface import CANInterface
from PyQt6.QtCore import Qt

class TestCANUI:
    @pytest.fixture
    def app(self, qtbot):
        """
        Fixture to create a QApplication and CANDataVisualizerApp for testing.
        """
        test_app = CANDataVisualizerApp()
        qtbot.addWidget(test_app)
        return test_app

    def test_ui_initialization(self, app):
        """
        Test that the UI initializes correctly with default settings.
        """
        assert app.windowTitle() == "CAN Data Visualizer"
        assert app.can_interface is not None
        assert isinstance(app.can_interface, CANInterface)

    def test_connection_button_initial_state(self, app):
        """
        Test the initial state of the connection button.
        """
        assert app.connect_button.text() == "Connect"
        assert not app.connect_button.isChecked()

    def test_connection_button_toggle(self, app, qtbot):
        """
        Test that clicking the connection button changes its state and connects/disconnects the CAN interface.
        """
        # Initial state
        assert not app.can_interface.is_connected()

        # Simulate button click to connect
        qtbot.mouseClick(app.connect_button, Qt.MouseButton.LeftButton)  # Use Qt.MouseButton
        assert app.connect_button.text() == "Disconnect"
        assert app.can_interface.is_connected()

        # Simulate button click to disconnect
        qtbot.mouseClick(app.connect_button, Qt.MouseButton.LeftButton)
        assert app.connect_button.text() == "Connect"
        assert not app.can_interface.is_connected()

    def test_received_frame_display(self, app, qtbot, monkeypatch):
        """
        Test that received CAN frames are displayed in the UI.
        """
        # Mock a CAN frame
        mock_frame = type('MockCANFrame', (), {
            'arbitration_id': 0x123,
            'data': bytes([0x01, 0x02, 0x03, 0x04]),
            'dlc': 4
        })()

        # Monkeypatch the receive_frame method to return our mock frame
        def mock_receive_frame(self, timeout=1.0):
            return mock_frame
        monkeypatch.setattr(CANInterface, 'receive_frame', mock_receive_frame)

        # Connect the interface
        qtbot.mouseClick(app.connect_button, Qt.MouseButton.LeftButton)

        # Trigger frame reception
        app.update_can_data()

        # Check that the frame is displayed
        assert "0x123" in app.data_display.toPlainText()
        assert "01 02 03 04" in app.data_display.toPlainText()

    def test_graphing_tab_initialization(self, app):
        """
        Test that the graphing tab is created with the correct number and type of graphs.
        """
        # Check graphing tab exists
        graphing_tab_index = app.tab_widget.indexOf(app.graphing_tab)
        assert graphing_tab_index != -1
        
        # Check graph plots are created
        expected_signals = ['RPM', 'Speed', 'Temperature', 'Voltage']
        assert len(app.graph_plots) == len(expected_signals)
        
        # Verify each graph plot
        for signal in expected_signals:
            assert signal in app.graph_plots
            graph = app.graph_plots[signal]
            
            # Check graph components
            assert 'widget' in graph
            assert 'curve' in graph
            assert 'data_x' in graph
            assert 'data_y' in graph
            
            # Verify widget is a PlotWidget
            assert isinstance(graph['widget'], pg.PlotWidget)
            
            # Verify initial data is empty
            assert len(graph['data_x']) == 0
            assert len(graph['data_y']) == 0

    def test_update_graph_data(self, app):
        """
        Test the update_graph_data method for a single signal.
        """
        signal = 'RPM'
        
        # Initial state
        assert len(app.graph_plots[signal]['data_x']) == 0
        assert len(app.graph_plots[signal]['data_y']) == 0
        
        # Update graph with multiple data points
        test_values = [50, 75, 100]
        for value in test_values:
            app.update_graph_data(signal, value)
        
        # Verify data points are added correctly
        graph = app.graph_plots[signal]
        assert len(graph['data_x']) == len(test_values)
        assert len(graph['data_y']) == len(test_values)
        assert graph['data_y'] == test_values
        
        # Verify data point indexing
        assert graph['data_x'] == list(range(len(test_values)))

    def test_graph_data_point_limit(self, app):
        """
        Test that graph data points are limited to the last 100 points.
        """
        signal = 'Speed'
        
        # Add more than 100 data points
        for i in range(150):
            app.update_graph_data(signal, i)
        
        # Verify only last 100 points are kept
        graph = app.graph_plots[signal]
        assert len(graph['data_x']) == 100
        assert len(graph['data_y']) == 100
        
        # Verify the last points are correct
        assert graph['data_y'][0] == 50  # 50th point
        assert graph['data_y'][-1] == 149  # last point

    def test_update_can_data_graph_update(self, app, monkeypatch, capfd):
        """
        Test that update_can_data method updates graph data.
        """
        # Mock random to have predictable values
        def mock_random_uniform(a, b):
            return 50  # Fixed value for testing
        monkeypatch.setattr('random.uniform', mock_random_uniform)
        
        # Initial state check
        for signal in ['RPM', 'Speed', 'Temperature', 'Voltage']:
            print(f"Initial {signal} data_y: {app.graph_plots[signal]['data_y']}")
            assert len(app.graph_plots[signal]['data_y']) == 0
        
        # Call update method
        app.update_can_data()
        
        # Verify graphs are updated with fixed value
        for signal in ['RPM', 'Speed', 'Temperature', 'Voltage']:
            graph = app.graph_plots[signal]
            print(f"{signal} data_y after update: {graph['data_y']}")
            assert len(graph['data_y']) == 1
            assert graph['data_y'][0] == 50

        # Capture and print any output for debugging
        out, err = capfd.readouterr()
        print("Captured stdout:", out)
        print("Captured stderr:", err)
