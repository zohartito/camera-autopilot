import SwiftUI
import Capacitor

// Returns the subclass that registers AutopilotMedia (it lived in Main.storyboard before Capacitor 9).
public struct CapacitorView: UIViewControllerRepresentable {
    public func makeUIViewController(context: Context) -> CAPBridgeViewController {
        AutopilotViewController()
    }

    public func updateUIViewController(_ vc: CAPBridgeViewController, context: Context) {}
}
