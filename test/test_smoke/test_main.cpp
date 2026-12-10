// Placeholder so `pio test -e native` runs. Protocol tests land with lib/proto.
#include <unity.h>

void setUp() {}
void tearDown() {}

void test_toolchain() { TEST_ASSERT_EQUAL(4, 2 + 2); }

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_toolchain);
  return UNITY_END();
}
