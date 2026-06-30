# Flutter wrapper
-keep class io.flutter.app.** { *; }
-keep class io.flutter.plugin.** { *; }
-keep class io.flutter.util.** { *; }
-keep class io.flutter.view.** { *; }
-keep class io.flutter.** { *; }
-keep class io.flutter.plugins.** { *; }

# TensorFlow Lite - CRITICAL
-keep class org.tensorflow.lite.** { *; }
-keep class org.tensorflow.lite.gpu.** { *; }
-keepclassmembers class * {
    @org.tensorflow.lite.annotations.UsedByReflection *;
}
-dontwarn org.tensorflow.lite.**

# Keep all native methods
-keepclasseswithmembernames class * {
    native <methods>;
}

# Don't obfuscate TFLite
-keepattributes *Annotation*
-keepattributes Signature
-keepattributes Exception