from pathlib import Path
import sys
f=Path(sys.argv[1])/'src/core/system/slam.cc'
assert 'S10_TRACE_FRAMES' not in f.read_text()
s=f.read_text().replace('#include <filesystem>', '#include <filesystem>\n#include <fstream>')
at='    // auto global_map_no_loop'
assert s.count(at)==1
s=s.replace(at,'''    // Test-only, after both processing queues have drained.
    if (std::getenv("S10_TRACE_FRAMES")) {
        std::ofstream trace("keyframes.bin", std::ios::binary);
        for (auto &kf : lio_->GetAllKeyframes()) {
            Eigen::Matrix4d raw = kf->GetLIOPose().matrix();
            Eigen::Matrix4d opt = kf->GetOptPose().matrix();
            trace.write(reinterpret_cast<const char*>(raw.data()), 16*sizeof(double));
            trace.write(reinterpret_cast<const char*>(opt.data()), 16*sizeof(double));
            auto cloud = kf->GetCloud();
            uint32_t size = cloud->size();
            trace.write(reinterpret_cast<const char*>(&size), 4);
            for (auto &p : cloud->points) {
                float pt[3]{p.x, p.y, p.z};
                trace.write(reinterpret_cast<const char*>(pt),sizeof(pt));
            }
        }
    }
'''+at)
f.write_text(s)
